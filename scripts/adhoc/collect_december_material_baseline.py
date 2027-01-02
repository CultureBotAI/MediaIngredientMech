"""Project the December KGM source ledgers to material vocabulary for MIM intake.

For the expansion of issue 1638, December 2026. Inputs are the original
MediaDive endpoint/compound inventory and the reconciled source-review tables.
The TSV keeps material identities only. It deliberately preserves the entire
MediaDive route census, including terms that already have external endpoints.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

VOCAB = ("producer", "role", "source_id", "label", "target_id")
PINS = {
    "endpoints": "904fec173117196625edfbf1531f5b84a0dc89cac9f6284b227d17e99825518b",
    "compounds": "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    "case_index": "772be2c8f1205088fdbc2c24ba68e4b65abe6cb7aabd2d52e02ed15436b2cf70",
    "open_queue": "60bb9e0d69f5aea3112847c8b83904a8e32b5f71a9853ea69dd013d383f07ecf",
    "verified": "67bf2837282d86b5738097215d2a4d5cb423ab6252ee42cdb4b0df97df83a68f",
}
CHEBI_PIN = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
REGISTRY_PIN = "394a83a7e64a577d304be624f0a2a69e956043b102aa0d02a25adbb56cf4a760"
CATALOG_TERMS = {
    "agar",
    "agarose",
    "bacto agar",
    "bacto peptone",
    "beef extract",
    "bovine serum albumin",
    "casein",
    "casein hydrolysate",
    "casamino acids",
    "corn steep liquor",
    "gelatin",
    "malt extract",
    "meat extract",
    "peptone",
    "potato starch",
    "proteose peptone",
    "soluble starch",
    "soy peptone",
    "soya peptone",
    "starch",
    "tryptone",
    "yeast extract",
}
CONTEXT = re.compile(
    r"[\x00-\x1f\x7f;:=%<>/@\\]|\b(?:pH|CFU|strain|isolate|inocul\w*|autoclav\w*|"
    r"sterili\w*|incubat\w*|prepare\w*|preparation|made|use[sd]?|dissolv\w*|adjust\w*|"
    r"heat(?:ed|ing)?|filter(?:ed|ing)?|mixture|medium|media|broth|culture|organism|"
    r"grow\w*|concentration|w[./]v|v[./]v|added|add|with|from|plus|containing|"
    r"contamin\w*|stock|solution|recipe|instructions|sample|sp\.|subsp\.|strain|"
    r"coli|bacillus|escherichia|staphylococcus|salmonella|pseudomonas|bacter\w*|"
    r"mycobacter\w*|clostrid\w*|candida|virus|saccharomyces)\b|"
    r"\d(?:[.,]\d+)?\s*(?:[%°×]|(?:[fpnumkµμ]?[gl]|[umµμnk]?mol|"
    r"[numkµμ]?M|gallons?|ounces?|drops?|lit(?:er|re)s?|grams?|hours?|minutes?|rpm)\b)|"
    r"\b(?:mg|mcg|kg|ml|mL|µg|μg|w/v|v/v|ppm|ppb)\b",
    re.I,
)


CHEMICAL_SALT = re.compile(
    r"(?:alumin(?:um|ium)|ammonium|barium|calcium|cadmium|chromium|cobalt|copper|ferric|ferrous|iron|"
    r"lithium|magnesium|manganese|nickel|potassium|sodium|strontium|zinc)(?:\s*\([ivx]+\))?\s+"
    r"(?:(?:di|mono|tri)basic\s+|(?:di|mono)?hydrogen\s*)?(?:acetate|bicarbonate|borate|bromide|"
    r"carbonate|chloride|citrate|fluoride|formate|gluconate|glutamate|hydroxide|iodide|lactate|"
    r"molybdate|nitrate|nitrite|oxalate|oxide|phosphate|pyrophosphate|selenate|selenite|"
    r"succinate|sulfate|sulfide|sulfite|sulphate|tartrate|thiosulfate|tungstate)"
    r"(?:[, ]+(?:anhydrous|(?:di|mono|tri)basic|(?:mono|di|tri|tetra|penta|hexa|hepta|octa|nona|deca|dodeca)?hydrate))*",
    re.I,
)
SENSITIVE_CANONICAL_CUES = re.compile(
    r"\b(?:cells?|lysate|homogenate|pellets?|suspension|sterile|"
    r"supplemented|supernatant|wastewater|effluent|inoculum|enriched)\b",
    re.I,
)


def pin(path, expected):
    with path.open("rb") as stream:
        measured = hashlib.file_digest(stream, "sha256").hexdigest()
    if measured != expected:
        raise ValueError(f"Input fingerprint differs: {path.name}")
    return measured


def material_key(name):
    """Allow ordinary sentence-initial capitalization, preserving chemical notation and symbols."""
    name = unicodedata.normalize("NFC", name.strip())
    if len(name) >= 4 and name[1].islower() and name[0].isupper():
        return name[0].lower() + name[1:]
    return name


def standalone(name):
    return bool(
        isinstance(name, str)
        and 0 < len(name) <= 180
        and not CONTEXT.search(name)
        and name.strip()
        and any(c.isalpha() for c in name)
    )


def positive_names(db, raw_terms, registry_names):
    """Accept whole source names independently confirmed by a current structured ChEBI term or bounded generic catalog."""
    words = {material_key(name) for name in raw_terms if standalone(name)}
    catalog = {material_key(name) for name in registry_names if material_key(name) in CATALOG_TERMS}
    hits = defaultdict(set)
    for curie, value in db.execute(
        "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym') AND value IS NOT NULL"
    ):
        if curie.startswith("CHEBI:") and material_key(value) in words:
            hits[material_key(value)].add(curie)
    terms = sorted(set().union(*hits.values())) if hits else []
    current = set()
    for start in range(0, len(terms), 300):
        batch = terms[start : start + 300]
        parameters = ",".join("?" for _ in batch)
        values = defaultdict(lambda: defaultdict(set))
        for curie, pred, val, obj in db.execute(
            f"SELECT subject,predicate,value,object FROM statements WHERE subject IN ({parameters}) "
            "AND predicate IN ('rdfs:label','owl:deprecated','IAO:0100001','chemrof:inchi_string','chemrof:inchi_key_string')",
            batch,
        ):
            if val is not None or obj is not None:
                values[curie][pred].add(str(val if val is not None else obj))
        for curie, v in values.items():
            if (
                len(v["rdfs:label"]) == 1
                and standalone(next(iter(v["rdfs:label"])))
                and not v["IAO:0100001"]
                and not (v["owl:deprecated"] - {"false", "0"})
                and len(v["chemrof:inchi_key_string"]) == 1
                and len(v["chemrof:inchi_string"]) == 1
                and re.fullmatch(
                    r"[A-Z]{14}-[A-Z]{10}-[A-Z]", next(iter(v["chemrof:inchi_key_string"]))
                )
                and next(iter(v["chemrof:inchi_string"])).startswith("InChI=1S/")
            ):
                current.add(curie)
    return dict.fromkeys(words & catalog, "named_generic_in_registry") | {
        word: "independent_chebi_whole_name"
        for word, ids in hits.items()
        if len(ids) == 1 and ids <= current
    }


def independent_label(name, authorities):
    """Do not derive labels by truncating or stripping context from a source field."""
    if not standalone(name):
        return "", "context_quantity_or_empty"
    basis = authorities.get(material_key(name))
    return (name, basis) if basis else ("", "no_unambiguous_standalone_authority")


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def collect(args):
    for name, expected in PINS.items():
        pin(getattr(args, name), expected)
    cases = {r["source_id"]: r["source_label"] for r in rows(args.case_index)}
    original = json.loads(args.compounds.read_bytes())
    terms = set()
    for row in rows(args.endpoints):
        sid = row["source_id"]
        number = sid.removeprefix("mediadive.ingredient:")
        term = original[number]
        if str(term["compound_id"]) != number:
            raise ValueError(f"MediaDive ID mismatch: {number}")
        target = row["ordinary_candidate_endpoints"]
        terms.add(("MediaDive", "medium_ingredient", sid, term["compound"], target))
    media = {r[2] for r in terms}
    if len(media) != 1214 or {s.split(":")[1] for s in media} != set(original):
        raise ValueError("Incomplete MediaDive endpoint census")

    priority = {}
    for path in (args.open_queue, args.verified):
        for row in rows(path):
            sid, producer = row["source_id"], row["lane"]
            priority[(producer, sid)] = (
                "verified" if path == args.verified else row["priority"],
                row.get("historical_cm_disposition", ""),
            )
            if producer == "MediaDive":
                if sid not in media:
                    raise ValueError(f"Prior MediaDive case missing from census: {sid}")
                continue
            role = (
                "medium_material_reference"
                if producer == "CultureMech"
                else "legacy_chemical_candidate"
            )
            terms.add((producer, role, sid, cases[sid], ""))
    if len(terms) != 6313 or len({(r[0], r[2]) for r in terms}) != len(terms):
        raise ValueError("Expanded December baseline differs from its authenticated input scopes")
    if args.only_id:
        terms = {row for row in terms if row[2] == args.only_id}
        if not terms:
            raise ValueError("Source ID is absent from the selected baseline")
    sources = {
        "chebi_db": pin(args.chebi_db, CHEBI_PIN),
        "registry_index": pin(args.registry_index, REGISTRY_PIN),
    }
    with args.registry_index.open(encoding="utf-8", newline="") as stream:
        by_name = defaultdict(set)
        all_owners = set()
        for r in csv.DictReader(stream):
            owner = r["mim_id"]
            if owner in all_owners or not re.fullmatch(r"MIM:[0-9]{7}", owner):
                raise ValueError("Duplicate or invalid canonical MIM record")
            all_owners.add(owner)
            by_name[material_key(r["preferred_term"])].add(owner)
        if len(all_owners) != 2956:
            raise ValueError("Incomplete canonical MIM record index")
        names = {name for name, owners in by_name.items() if len(owners) == 1}
    with sqlite3.connect(args.chebi_db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        positive = positive_names(db, {row[3] for row in terms}, names)
    for name in names:
        if standalone(name) and CHEMICAL_SALT.fullmatch(name):
            positive.setdefault(name, "unique_canonical_mim_standalone_salt")
    summary_path = args.out.with_suffix(".label-summary.json")
    owner_path = args.out.with_suffix(".canonical-owner-leads.tsv")
    for path in (summary_path, owner_path):
        if path.exists():
            raise FileExistsError(path)
    summary = defaultdict(Counter)
    identifiers = hashlib.sha256()
    hints = 0
    context_on_registry = 0
    with (
        args.out.open("x", newline="", encoding="utf-8") as stream,
        owner_path.open("x", newline="", encoding="utf-8") as compact,
    ):
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        hint_writer = csv.writer(compact, delimiter="\t", lineterminator="\n")
        hint_writer.writerow(
            [
                "producer",
                "source_id",
                "preferred_name_candidate_mim_id",
                "evidence",
                "prior_priority",
                "historical_cm_disposition",
            ]
        )
        writer.writerow(VOCAB)
        for producer, role, sid, original_name, target in sorted(terms):
            label, basis = independent_label(original_name, positive)
            key = material_key(original_name)
            if not label and key in names:
                gate, disposition = priority.get((producer, sid), ("", ""))
                hint_writer.writerow(
                    (
                        producer,
                        sid,
                        next(iter(by_name[key])),
                        "candidate_only_whole_preferred_name",
                        gate,
                        disposition,
                    )
                )
                hints += 1
                if standalone(original_name) and SENSITIVE_CANONICAL_CUES.search(original_name):
                    context_on_registry += 1
            summary[producer][basis] += 1
            identifiers.update(
                (json.dumps([producer, role, sid, target], ensure_ascii=False) + "\n").encode()
            )
            writer.writerow((producer, role, sid, label, target))
    count = sum(sum(c.values()) for c in summary.values())
    held = sum(
        c["context_quantity_or_empty"] + c["no_unambiguous_standalone_authority"]
        for c in summary.values()
    )
    with args.out.open("rb") as stream:
        output_pin = hashlib.file_digest(stream, "sha256").hexdigest()
    with summary_path.open("x", encoding="utf-8") as stream:
        json.dump(
            {
                "schema_version": 1,
                "source_rows": count,
                "retained_labels": count - held,
                "labels_needing_separate_review": held,
                "label_basis_by_producer": summary,
                "suppressed_label_single_preferred_owner_leads": hints,
                "canonical_names_passing_initial_screen_with_additional_context_cues": context_on_registry,
                "canonical_owner_leads_sha256": hashlib.sha256(owner_path.read_bytes()).hexdigest(),
                "source_coordinate_sha256": identifiers.hexdigest(),
                "vocabulary_sha256": output_pin,
                "input_sha256": dict(PINS, **sources),
                "scope": "All original source identities, roles and endpoint routes retained. Label equivalence is vocabulary evidence, not a reviewed MIM mapping.",
            },
            stream,
            sort_keys=True,
            indent=2,
        )
        stream.write("\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for argument in (*PINS, "chebi_db", "registry_index", "out"):
        ap.add_argument("--" + argument.replace("_", "-"), required=True, type=Path)
    ap.add_argument("--only-id", help="Write just this one material for the initial readback.")
    collect(ap.parse_args())
