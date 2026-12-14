"""Project the M5 BacDive snapshot to distinct material vocabulary and a hash receipt, 2026-12-07.

Inputs are the pinned native data, producer code, and finite corrections. No source observation
is materialized or written. --one limits publication to one selected material source label.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import quote, unquote

import ijson

HEADER = ("producer", "role", "source_id", "label", "target_id")
RAW = "data/raw/bacdive_strains.json"
ASSAYS = "data/raw/assay_kits_simple.json"
BASE = "kg_microbe/transform_utils/bacdive/"
EC = BASE + "tmp/bacdive_mappings.tsv"
POLICY = "mappings/canonical/bacdive_ec_substrate_corrections.tsv"
FINAL = "data/transformed/bacdive/source_finalization.json"
AUDIT = "data/transformed/bacdive/ec_substrate_corrections.tsv"
CONFLICT = "data/transformed/bacdive/chemical_identity_conflicts.jsonl"
MEDIUM_LINKS = "data/transformed/bacdive/bacdive_media_links.txt"
MEDIUM_INDEX = "data/raw/mediadive.json"
LOOKUP = BASE + "metabolite_mapping.json"
PINS = {
    RAW: "57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2",
    MEDIUM_LINKS: "f17898894c1008f5e5ab3623289b9b3123e94899b42309d2d89fffab543a6e5e",
    MEDIUM_INDEX: "454a3d3b5061bd2347f9520dafe2746a50e830611cb8753eb7e8ea4f9bde12f0",
    ASSAYS: "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205",
    EC: "f39e9753fe2879877b2cba51c9896f44515f3a5785e790deb0d0bd5ca02c9379",
    POLICY: "fe02d844d13f7a052d44d10e5568b264485ea0f4657c3cbf234389bf80d0eacb",
    AUDIT: "4394c6bb3f98e3be6e6e9302ec295c99b8dfe805195c3d138a8446e9b0bf6bc9",
    FINAL: "6e1f02f9500ff880bbcdc419f0e07490a009d2691ce08eb154b90357a6552822",
    CONFLICT: "b2fb84d2390add8181006d9916d6e308a257b68dc387dcd1cec9b30fb95febd2",
    LOOKUP: "8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10",
    BASE + "bacdive.py": "c2446a6a5daf2ed87bf1d0aefa625ed51324898b854d8f9f0fdf9a5e00d5af72",
    "kg_microbe/utils/mapping_file_utils.py": "612ea15a0c8670d160d5d5f5be7d8feb66cca07ec12d81230afdb5fa7a6aa23f",
}
NUTRIENTS = {
    "carbon source",
    "nitrogen source",
    "energy source",
    "sulfur source",
    "electron acceptor",
    "electron donor",
}
TEST_TYPES = {
    "assimilation",
    "builds acid from",
    "builds base from",
    "builds gas from",
    "degradation",
    "fermentation",
    "hydrolysis",
    "oxidation",
    "reduction",
    "respiration",
    "aerobic catabolization",
    "anaerobic catabolization",
    "growth",
    "aerobic growth",
    "anaerobic growth",
    "anaerobic growth in the dark",
    "anaerobic growth with light",
    "required for growth",
}
# Keep explicit standalone names. Do not transport procedural, quantitative, or contextual labels.
CONTEXT = re.compile(
    r"[\t\r\n\x00-\x1f]|https?://|%|\b(?:media|medium|broth|strain|strains|cultivation|culture|incubation|"
    r"recipe|inoculum|agar plate|organism|isolated from|cells of|cell suspension|"
    r"Escherichia|Pseudomonas|Bacillus|Staphylococcus|Salmonella|Mycobacterium|Clostridium|"
    r"DSM\s*\d+|ATCC\s*\d+|mg/ml|g/l|ml/l|pH\s*\d+)\b|°[CF]",
    re.I,
)
PLACEHOLDERS = {
    "",
    "-",
    "?",
    "unknown",
    "none",
    "not applicable",
    "na",
    "n/a",
    "no substrate",
    "water control",
    "control",
}
KEY = "bacdive.material-label:"
TARGET = re.compile(
    r"(?:CHEBI:\d+|PubChem\.Compound:\d+|KEGG\.COMPOUND:C\d{5}|cas:\d{2,7}-\d{2}-\d)\Z"
)
EC_FIELDS = (
    "CHEBI_ID",
    "substrate",
    "KEGG_ID",
    "CAS_RN_ID",
    "EC_ID",
    "enzyme",
    "pseudo_CURIE",
    "reaction_name",
)


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def load_table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def chebi(value):
    if value in ("", None):
        return ""
    match = re.fullmatch(r"(?:CHEBI:)?(\d+)", str(value).strip())
    if not match:
        raise ValueError("Unrecognized source ChEBI scalar")
    return "CHEBI:" + match[1]


def tested_role(value):
    if value in NUTRIENTS:
        return "tested_" + value.replace(" ", "_")
    if value in TEST_TYPES:
        return "tested_utilization_substrate"
    if value in (None, "", "other"):
        return ""
    raise ValueError("Unrecognized native utilization role")


def eligible_label(label):
    return (
        isinstance(label, str)
        and label.casefold().strip() not in PLACEHOLDERS
        and not CONTEXT.search(label)
    )


class Vocabulary:
    def __init__(self, one):
        self.one = one
        self.rows = set()
        self.excluded = defaultdict(set)
        self.conflicting = set()

    def add(self, role, label, target=""):
        if not eligible_label(label):
            self.excluded["nonmaterial_or_contextual_label"].add(label)
            return
        if self.one is not None and label != self.one:
            return
        if target and not TARGET.fullmatch(target):
            raise ValueError("Unexpected target namespace or identifier syntax")
        if target == "CHEBI:8309" and re.fullmatch(r"polymyxin[ _-]+b", label.strip(), re.I):
            self.conflicting.add((label, target))
            role += "_identity_withheld"
            target = ""
        self.rows.add(("bacdive", role, KEY + quote(label, safe=""), label, target))


def native_terms(repo, vocabulary):
    section = "item.Physiology and metabolism."
    blocks = {}
    for name in (
        "metabolite utilization",
        "metabolite production",
        "metabolite tests",
        "antibiotic resistance",
    ):
        for suffix in ("", ".item"):
            blocks[section + name + suffix] = name
    fields = {"metabolite", "Chebi-ID", "ChEBI", "kind of utilization tested"}
    cached = {}
    medium_urls = set()
    medium_names = set()
    ref = "item.Culture and growth conditions.culture medium"
    link_paths = {f"{ref}.link", f"{ref}.item.link"}
    name_paths = {f"{ref}.name", f"{ref}.item.name"}
    with (repo / RAW).open("rb") as stream:
        for prefix, event, value in ijson.parse(stream):
            if event == "string" and value and value != "None":
                if prefix in link_paths:
                    medium_urls.add(value)
                if prefix in name_paths:
                    medium_names.add(hashlib.sha256(value.encode("utf-8")).digest())
            if prefix in blocks:
                if event == "start_map":
                    cached[prefix] = {}
                elif event == "end_map":
                    entry = cached.pop(prefix)
                    label = entry.get("metabolite")
                    if not isinstance(label, str) or not label:
                        continue
                    block = blocks[prefix]
                    if block == "metabolite utilization":
                        role = tested_role(entry.get("kind of utilization tested"))
                        if role:
                            vocabulary.add("native_" + role, label, chebi(entry.get("Chebi-ID")))
                        else:
                            vocabulary.excluded["native_untyped_utilization"].add(label)
                    else:
                        vocabulary.excluded["native_" + block.replace(" ", "_")].add(label)
                continue
            if event in {"string", "number", "null"} and cached:
                parent, _, field = prefix.rpartition(".")
                if parent in cached and field in fields:
                    cached[parent][field] = value
    return medium_reference_counts(repo, medium_urls, medium_names)


def medium_reference_counts(repo, urls, names):
    """Read only original medium IDs for an independent reference count. Export no names, URLs or members."""
    with (repo / MEDIUM_INDEX).open("rb") as stream:
        known = {str(value) for value in ijson.items(stream, "data.item.id")}
    exact, pdf, unresolved = set(), set(), set()
    base = "https://mediadive.dsmz.de/medium/"
    for url in urls:
        if url.startswith(base):
            exact.add(url.removeprefix(base))
        elif "www.dsmz.de/microorganisms/medium/pdf/DSMZ_Medium" in url:
            match = re.search(r"DSMZ_Medium(\d+)\.pdf", url)
            if match:
                pdf.add(match[1])
            else:
                unresolved.add(url)
        else:
            unresolved.add(url)
    lines = (repo / MEDIUM_LINKS).read_text().splitlines()
    reported = {line for line in lines if line.strip() and not line.startswith("#")}
    if unresolved != reported:
        raise ValueError(
            "Medium reference census does not match the finalized unresolved-link sidecar"
        )
    referenced = exact | pdf
    return {
        "distinct_medium_names": len(names),
        "distinct_urls": len(urls),
        "provider_medium_index_ids": len(known),
        "direct_ids": len(exact),
        "numeric_pdf_ids": len(pdf),
        "distinct_recognized_reference_ids": len(referenced),
        "exact_index_overlap": len(referenced & known),
        "recognized_ids_missing_from_index": len(referenced - known),
        "unresolved_distinct_urls": len(unresolved),
        "medium_constituents_examined": 0,
    }


def assay_terms(repo, vocabulary):
    data = json.loads((repo / ASSAYS).read_bytes())
    for record in data["metabolites"]:
        roles = {tested_role(item) for item in record["utilization_test_types"]} - {""}
        if not roles:
            vocabulary.excluded["dictionary_without_qualified_substrate_role"].add(record["name"])
            continue
        targets = [chebi(item) for item in record["chebi_id"]]
        if not targets:
            targets = ["PubChem.Compound:" + str(item) for item in record["pubchem_cid"]]
        for role in roles:
            for target in targets or [""]:
                vocabulary.add("catalog_" + role, record["name"], target)
    chemical_wells = 0
    for kit in data["api_kits"]:
        if not kit["kit_name"]:
            continue
        for well in kit["wells"]:
            if well["type"][:1] != ["chemical"] or not well["name"]:
                continue
            names, ids = well["chebi_name"], well["chebi_id"]
            if len(names) != len(ids):
                raise ValueError("Assay chemical names and identifiers do not align")
            chemical_wells += 1
            for name, term in zip(names, ids, strict=True):
                vocabulary.add("candidate_only_assay_chemical_reagent", name, chebi(term))
    return {"catalog_entries": len(data["metabolites"]), "chemical_reagent_wells": chemical_wells}


def ec_terms(repo, vocabulary):
    policy = {tuple(rule[key] for key in EC_FIELDS): rule for rule in load_table(repo / POLICY)}
    audited = {row["correction_id"] for row in load_table(repo / AUDIT)}
    seen = set()
    table = load_table(repo / EC)
    for row in table:
        if tuple(row) != EC_FIELDS:
            raise ValueError("Unexpected substrate vocabulary columns")
        rule = policy.get(tuple(row.values()))
        if rule:
            seen.add(rule["correction_id"])
            target = chebi(rule["corrected_chebi_id"])
        else:
            target = chebi(row["CHEBI_ID"])
        if not target:
            if row["KEGG_ID"]:
                target = row["KEGG_ID"].replace("KEGG:", "KEGG.COMPOUND:")
            elif row["CAS_RN_ID"]:
                target = row["CAS_RN_ID"].replace("CAS-RN:", "cas:")
        role = (
            "ec_substrate"
            if row["EC_ID"] and (rule or row["CHEBI_ID"])
            else "candidate_only_legacy_table_substrate"
        )
        if target and not TARGET.fullmatch(target):
            vocabulary.excluded["table_malformed_external_identifier"].add(row["substrate"])
            role += "_identifier_withheld"
            target = ""
        vocabulary.add(role, row["substrate"], target)
    if seen != audited or seen != {rule["correction_id"] for rule in policy.values()}:
        raise ValueError("Native BacDive corrections and frozen audited membership differ")
    return {"legacy_table_entries": len(table), "corrected_native_rows": len(seen)}


def verify(repo):
    for relative, pin in PINS.items():
        if sha(repo / relative) != pin:
            raise ValueError(f"Snapshot changed: {relative}")
    final = json.loads((repo / FINAL).read_bytes())
    referenced = {item["sha256"] for item in final["inputs"]}
    if PINS[RAW] not in referenced:
        raise ValueError("Raw input outside native finalization")
    for key, filename in (
        ("ec_substrate_correction_policy", POLICY),
        ("ec_substrate_legacy_mapping", EC),
    ):
        if final["consumed_inputs"][key]["sha256"] != PINS[filename]:
            raise ValueError("Native EC substrate source or policy was not finalized")
    if final["producer_audit_members"][Path(AUDIT).name]["sha256"] != PINS[AUDIT]:
        raise ValueError("Native correction sidecar was not finalized")


def conflict_summary(repo):
    # No organism identifier, observation, or typed source record is retained.
    reasons, targets, diagnostic_ids = set(), set(), set()
    total = 0
    with (repo / CONFLICT).open("rb") as stream:
        for prefix, event, value in ijson.parse(stream, multiple_values=True):
            if (prefix, event) == ("", "end_map"):
                total += 1
            elif event == "string" and prefix == "reason":
                reasons.add(value)
            elif event == "string" and prefix == "original_object":
                targets.add(value)
            elif event == "string" and prefix == "local_id":
                diagnostic_ids.add(value)
    if reasons != {"explicit_polymyxin_b_name_b1_identifier_conflict"} or targets != {"CHEBI:8309"}:
        raise ValueError("Unexpected native identity conflict")
    return {
        "diagnostic_rows": total,
        "distinct_local_conflict_ids": len(diagnostic_ids),
        "conflicting_targets": sorted(targets),
    }


def build(args):
    repo = args.repo.resolve()
    verify(repo)
    vocabulary = Vocabulary(args.one)
    scope = assay_terms(repo, vocabulary)
    scope.update(ec_terms(repo, vocabulary))
    scope["medium_references"] = native_terms(repo, vocabulary)
    scope["legacy_lookup_entries_excluded_as_independent_evidence"] = len(
        json.loads((repo / LOOKUP).read_bytes())
    )
    if not vocabulary.rows or (args.one and {row[3] for row in vocabulary.rows} != {args.one}):
        raise ValueError("No material vocabulary for the selected scope")
    args.tsv.parent.mkdir(parents=True, exist_ok=True)
    if args.tsv.exists() or args.receipt.exists():
        raise FileExistsError("Select new output paths")
    with args.tsv.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(sorted(vocabulary.rows))
    readback = load_table(args.tsv)
    if (
        not readback
        or tuple(readback[0]) != HEADER
        or [tuple(r.values()) for r in readback] != sorted(vocabulary.rows)
    ):
        raise ValueError("Portable vocabulary failed row-by-row readback")
    if any(unquote(r["source_id"].removeprefix(KEY)) != r["label"] for r in readback):
        raise ValueError("Source label key did not round-trip")
    labels = {row[3] for row in vocabulary.rows}
    qualified = {row[3] for row in vocabulary.rows if not row[1].startswith("candidate_only_")}
    receipt = {
        "schema": "bacdive-material-vocabulary-v1",
        "snapshot": str(repo),
        "source_files": {str(repo / relative): pin for relative, pin in PINS.items()},
        "script_sha256": sha(Path(__file__)),
        "selection": args.one or "all",
        "columns": HEADER,
        "tsv_sha256": sha(args.tsv),
        "distinct_rows": len(vocabulary.rows),
        "distinct_source_ids": len(labels),
        "qualified_substrate_source_labels": len(qualified),
        "candidate_only_source_labels_without_qualified_substrate_role": len(labels - qualified),
        "distinct_nonempty_targets": len({row[4] for row in vocabulary.rows if row[4]}),
        "rows_by_role": dict(sorted(Counter(row[1] for row in vocabulary.rows).items())),
        "source_scope": scope,
        "native_identity_conflict": conflict_summary(repo),
        "withheld_label_target_pairs": [list(pair) for pair in sorted(vocabulary.conflicting)],
        "excluded_distinct_labels_by_reason": {
            key: len(items) for key, items in sorted(vocabulary.excluded.items())
        },
        "notes": [
            "bacdive.material-label is the percent-encoded exact source spelling, not a provider accession or a MIM ID.",
            "A tested utilization substrate can have either result. No result, condition, organism, recipe, medium, kit or well identifier is exported.",
            "Assay reagents reflect chemical-type reagents (MICRO:0000065). EC substrate requires EC and audited ChEBI (biolink:has_input); remaining explicitly labeled table substrates are separate.",
            "The reference dictionary's typed roles corroborate candidate vocabulary only. CHEBI, then other source-provided identifiers, take precedence. The original identifiers may be obsolete or disputed.",
            "Product-only, inhibition-only, test-only, untyped dictionary terms, nonchemical assay outputs, and medium references provide no independent inclusion. Exclusion counts cover overlapping source vocabularies.",
            "The 380 local conflict identifiers denote observation-level diagnostics of one disputed target, not 380 new substances; the unresolved target is absent from the target column.",
            "The manifest binds native inputs and the EC correction policy. The pinned assay dictionary is separately supplied auxiliary metadata beside the finalized raw data. This material vocabulary is not an admitted MIM mapping.",
        ],
    }
    with args.receipt.open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, indent=2, ensure_ascii=False, sort_keys=True)
        stream.write("\n")
    print(
        json.dumps(
            {
                key: receipt[key]
                for key in ("selection", "distinct_rows", "distinct_source_ids", "tsv_sha256")
            }
        )
    )


def verify_medium_index(args):
    """Cross-check the final vocabulary against the source-wide compound keys. No medium or compound values are loaded."""
    if args.one:
        raise ValueError("The independent catalog check requires the complete scalar source")
    expected = {
        args.check_medium_index: "904fec173117196625edfbf1531f5b84a0dc89cac9f6284b227d17e99825518b"
    }
    for name in (RAW, MEDIUM_LINKS, MEDIUM_INDEX):
        expected[args.repo / name] = PINS[name]
    base = args.repo / "data/raw/mediadive"
    current = base / "current.json"
    expected[current] = "8f92fa326a469e98e958724570c99c6c63419dbdbac9475dc6a73cacca456f51"
    for path, pin in expected.items():
        if sha(path) != pin:
            raise ValueError("Unrecognized native verification input")
    old = json.loads(args.source_receipt.read_bytes())
    if (
        sha(args.tsv) != old["tsv_sha256"]
        or old["tsv_sha256"] != "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
        or old["selection"] != "all"
    ):
        raise ValueError("BacDive vocabulary differs from its independently validated receipt")
    # The immutable data and independent ID census are the authority. A fresh
    # reproduction can legitimately have a new producer script checksum.
    urls, names = set(), set()
    block = "item.Culture and growth conditions.culture medium"
    links = {block + ".link", block + ".item.link"}
    labels = {block + ".name", block + ".item.name"}
    with (args.repo / RAW).open("rb") as stream:
        for prefix, event, value in ijson.parse(stream):
            if event == "string" and value and value != "None":
                if prefix in links:
                    urls.add(value)
                elif prefix in labels:
                    names.add(hashlib.sha256(value.encode("utf-8")).digest())
    media = medium_reference_counts(args.repo, urls, names)
    if old["source_scope"]["medium_references"] != media:
        raise ValueError("Independent native medium-reference readback differs")
    selected = json.loads(current.read_bytes())
    generation = base / "generations" / selected["generation_id"]
    manifest = generation / "manifest.json"
    if sha(manifest) != selected["manifest_sha256"]:
        raise ValueError("Authenticated MediaDive generation has changed")
    compound = generation / "compounds.json"
    pin = json.loads(manifest.read_bytes())["files"][compound.name]["sha256"]
    if sha(compound) != pin:
        raise ValueError("MediaDive source compound inventory differs from its native generation")
    # This file has compound IDs as root keys. Consult only those keys.
    with compound.open("rb") as stream:
        catalog = {
            f"mediadive.ingredient:{val}"
            for prefix, event, val in ijson.parse(stream)
            if not prefix and event == "map_key"
        }
    ledger = load_table(args.check_medium_index)
    endpoints = {row["source_id"] for row in ledger}
    if not catalog or len(endpoints) != len(ledger):
        raise ValueError("Empty catalog or duplicate external source IDs")
    expected[manifest] = selected["manifest_sha256"]
    expected[compound] = pin
    expected[args.tsv] = old["tsv_sha256"]
    expected[args.source_receipt] = sha(args.source_receipt)
    proof = {
        "schema": "bacdive-medium-reference-scope-v1",
        "script_sha256": sha(Path(__file__)),
        "source_files": {str(path.resolve()): digest for path, digest in expected.items()},
        "medium_reference_census": media,
        "generation_id": selected["generation_id"],
        "distinct_compound_catalog_ids": len(catalog),
        "distinct_december_endpoint_ids": len(endpoints),
        "shared_compound_ids": len(catalog & endpoints),
        "catalog_compound_ids_outside_december_endpoints": len(catalog - endpoints),
        "december_endpoint_ids_outside_catalog": len(endpoints - catalog),
        "medium_constituent_records_read": 0,
        "conclusion": "The selected source-wide compound keys cover the frozen generation. The native producer derives this index from the admitted MediaDive material, so it provides no independent knowledge of constituents of unmatched media. A missing medium reference cannot be counted as a missing ingredient or assigned a material owner.",
    }
    with args.receipt.open("x", encoding="utf-8") as stream:
        json.dump(proof, stream, indent=2, sort_keys=True)
        stream.write("\n")
    if json.loads(args.receipt.read_bytes()) != proof:
        raise ValueError("Source-wide catalog evidence failed readback")
    print(
        json.dumps(
            {
                key: proof[key]
                for key in (
                    "generation_id",
                    "shared_compound_ids",
                    "catalog_compound_ids_outside_december_endpoints",
                )
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--tsv", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument(
        "--one", help="One exact independently selected material label for a real canary"
    )
    parser.add_argument(
        "--check-medium-index",
        type=Path,
        help="Independently compare catalog IDs to this pinned December source endpoint ledger",
    )
    parser.add_argument(
        "--source-receipt",
        type=Path,
        help="Original scalar vocabulary receipt for the medium index check",
    )
    args = parser.parse_args()
    if bool(args.check_medium_index) != bool(args.source_receipt):
        parser.error("--source-receipt and --check-medium-index must be used together")
    if args.check_medium_index:
        verify_medium_index(args)
    else:
        build(args)
