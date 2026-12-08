"""Screen the December ingredient-ID inventory against the original DSMZ catalogue, 2026-12-07.

Inputs are immutable native identifiers, source-only substance vocabulary and reviewed SSSOM.
Output is a private proposal census for review. This command cannot change an owner or a graph.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import subprocess
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import yaml

PUBLIC = "865c13d8e6be03144d555babcc4e916ba98eef68"
PENDING = "68bba8a68c79049e7602e4b10a12b1baf700d840"
INPUTS = {
    "intake/owner-intake.tsv": "752d4660bbc51ace1c6997c87b9e26701a0b3c27cd517022c4a0fa97d94f3aeb",
    "coverage/material-coverage.tsv": "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78",
    "mediadive-catalog-download.json": "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    "mediadive-catalog-provenance.json": "56e49100a108e8dbfbf803eee8e9dec0dd8472bcbe01200e6fca856e4add7a8a",
}
DECISIONS = "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c"
CHEBI = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
PROPOSE = "propose_for_independent_source_review"


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pin(path, expected):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    require(actual == expected, f"Unexpected input bytes: {path.name}")


def tsv(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig")), delimiter="\t"))


def norm(label):
    """Only case and whitespace normalization of the entire name; preserve chemical symbols."""
    label = " ".join(unicodedata.normalize("NFC", label).split())
    return label if len(label) <= 3 else label.casefold()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def git_bytes(repo, rev, member):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{rev}:{member}"])


def secondary(value):
    match = re.fullmatch(r"(?:pubchem[.]compound|pubchem[.]cid):([1-9][0-9]*)", value, re.I)
    if match:
        return "pubchem.compound:" + match[1]
    match = re.fullmatch(r"cas:(\d{2,7}-\d\d-\d)", value, re.I)
    if match:
        return "cas:" + match[1]
    return ""


def cas_valid(value):
    if not re.fullmatch(r"\d{2,7}-\d\d-\d", value):
        return False
    digits = value.replace("-", "")
    return sum(n * int(v) for n, v in enumerate(digits[-2::-1], 1)) % 10 == int(digits[-1])


def projection(record):
    props = record.get("chemical_properties") or {}
    mapping = record.get("ontology_mapping") or {}
    identifiers = {
        v
        for v in (
            record["identifier"],
            mapping.get("ontology_id"),
            *(record.get("legacy_identifiers") or []),
        )
        if v
    }
    names = {norm(record["preferred_term"])}
    names.update(
        norm(s["synonym_text"])
        for s in record.get("synonyms") or []
        if s.get("synonym_type") in {"EXACT", "EXACT_SYNONYM"}
    )
    sec = {secondary(v) for v in identifiers} - {""}
    if props.get("cas_rn"):
        sec.add("cas:" + str(props["cas_rn"]))
    if props.get("pubchem_cid"):
        sec.add("pubchem.compound:" + str(props["pubchem_cid"]))
    return {
        "names": names,
        "identifiers": identifiers,
        "secondary": sec,
        "state": record.get("mapping_status"),
        "ontology_id": mapping.get("ontology_id"),
        "mapping_quality": mapping.get("mapping_quality"),
        "inchi": props.get("inchi"),
        "formula": props.get("molecular_formula"),
    }


def corpora(repo):
    owners = {}
    indices = {}
    rejected = set()
    pins = {}
    for revision, size in ((PUBLIC, 2956), (PENDING, 3368)):
        records = {}
        index = defaultdict(set)
        for kind in ("mapped", "unmapped"):
            path = f"data/curated/{kind}_ingredients.yaml"
            raw = git_bytes(repo, revision, path)
            pins[f"{revision}:{path}"] = digest(raw)
            for record in yaml.load(raw, Loader=yaml.CSafeLoader)["ingredients"]:
                owner = record["mim_id"]
                require(owner not in records, "Duplicate MIM owner")
                view = projection(record)
                records[owner] = view
                for term in view["names"] | view["secondary"] | view["identifiers"]:
                    index[term].add(owner)
        require(len(records) == size, "Unexpected MIM population")
        owners[revision], indices[revision] = records, index
        path = "mappings/unified_mapping_rejections.tsv"
        raw = git_bytes(repo, revision, path)
        pins[f"{revision}:{path}"] = digest(raw)
        for row in tsv(raw):
            rejected.add((norm(row["ingredient_name"]), row["rejected_id"].casefold()))
    return owners, indices, rejected, pins


class Authority:
    """Current ChEBI identity and possible alternative owners for only the queried substance keys."""

    def __init__(self, db, names, curies, secondaries):
        self.db = db
        self.names = defaultdict(set)
        self.xrefs = defaultdict(set)
        self.keys = defaultdict(set)
        self.alt = defaultdict(set)
        for subject, pred, val in db.execute(
            "SELECT subject,predicate,value FROM statements WHERE predicate IN "
            "('rdfs:label','oio:hasExactSynonym','oio:hasAlternativeId','oio:hasDbXref','chemrof:inchi_key_string') "
            "AND value IS NOT NULL"
        ):
            if pred in {"rdfs:label", "oio:hasExactSynonym"}:
                name = norm(val)
                if name in names:
                    self.names[name].add(subject)
            elif pred == "oio:hasDbXref":
                value = secondary(val)
                if value and value in secondaries:
                    self.xrefs[value].add(subject)
            elif pred == "oio:hasAlternativeId":
                if val in curies:
                    self.alt[val].add(subject)
            else:
                self.keys[val].add(subject)

    def facts(self, target):
        out = defaultdict(set)
        for prop, value in self.db.execute(
            "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?", (target,)
        ):
            if value is not None:
                out[prop].add(value)
        return out


def provider_refs(entry):
    cas = entry["CAS-RN"]
    pubchem = entry["PubChem"]
    values = set()
    valid = True
    if cas is not None:
        valid = isinstance(cas, str) and cas_valid(cas)
        values.add("cas:" + str(cas))
    if pubchem is not None:
        valid = valid and type(pubchem) is int and pubchem > 0
        values.add("pubchem.compound:" + str(pubchem))
    return values, valid


def source_key(entry):
    return f"mediadive.ingredient:{entry['id']}"


def release_indexes(rows):
    objects, by_owner = defaultdict(list), defaultdict(list)
    for row in rows:
        objects[row["object_id"]].append(row)
        by_owner[row["subject_id"]].append(row)
    return objects, by_owner


def assess(row, cov, native, rules):
    from rdkit import Chem

    sources, owner_index, rejects, db, release, by_owner, provider_index = rules
    sid = row["source_id"]
    action = row["intake_action"]
    owner_candidates = json.loads(row["published_candidates"])
    result = {
        "source_id": sid,
        "prior_intake_action": action,
        "prior_source_decision": cov["source_decision"],
        "catalogue_row_sha256": digest(canonical(native)),
    }
    if action != "verify_existing_owner":
        result.update(outcome=action)
        return result
    reasons = set()

    def check(condition, code):
        if not condition:
            reasons.add(code)

    check(
        not cov["prior_priority"]
        and cov["prior_reconciliation_required"] == "false"
        and not json.loads(cov["withheld_mim_ids"])
        and cov["source_decision"] == "open",
        "prior_source_review",
    )
    check(len(owner_candidates) == 1, "multiple_or_missing_published_owner")
    owner = owner_candidates[0] if len(owner_candidates) == 1 else ""
    check(not (set(json.loads(row["pending_owner_leads"])) - {owner}), "pending_owner_disagreement")
    name = norm(native["name"])
    cid = f"CHEBI:{native['ChEBI']}" if type(native["ChEBI"]) is int and native["ChEBI"] > 0 else ""
    check(bool(cid), "missing_original_chebi")
    frozen_names = {norm(s) for s in json.loads(row["source_labels"])}
    check(not frozen_names or frozen_names == {name}, "source_name_disagreement")
    frozen_ids = set(json.loads(row["source_target_ids"]))
    check(frozen_ids in ({cid}, {sid}), "source_identifier_disagreement")
    sec, valid = provider_refs(native)
    check(valid and sec, "missing_or_malformed_secondary_identifier")
    check(
        all(
            not (provider_index[k] - {cid})
            for k in {("name", name), *(("secondary", s) for s in sec)}
        ),
        "original_catalogue_points_to_other_chebi",
    )
    exact = [
        r
        for r in release[cid]
        if r["predicate_id"] == "skos:exactMatch" and r["disposition"] == "SUPPORTED"
    ]
    check(len(exact) == 1 and exact[0]["subject_id"] == owner, "no_unique_reviewed_exact_chebi")
    relevant = {cid, sid, *sec}
    check(
        not any(
            r["disposition"] == "WITHHOLD" or r["subject_id"] != owner
            for term in relevant
            for r in release[term]
        ),
        "released_hold_or_other_owner",
    )
    check(
        not any(
            r["object_id"].startswith("CHEBI:") and r["object_id"] != cid for r in by_owner[owner]
        ),
        "other_reviewed_chebi_on_owner",
    )
    check(
        not any((name, term.casefold()) in rejects for term in relevant),
        "historical_identifier_rejection",
    )
    check(not db.alt[cid], "alternative_chebi_identifier")
    f = db.facts(cid)
    check(
        bool(f["rdfs:label"]) and not (f["owl:deprecated"] & {"1", "true"}),
        "missing_or_deprecated_chebi",
    )
    check(db.names[name] == {cid}, "ambiguous_or_unconfirmed_chebi_name")
    key, inchi, formula = (
        f[p]
        for p in (
            "chemrof:inchi_key_string",
            "chemrof:inchi_string",
            "chemrof:generalized_empirical_formula",
        )
    )
    check(
        len(key) == len(inchi) == len(formula) == 1 and all(db.keys[k] == {cid} for k in key),
        "missing_or_nonunique_structure",
    )
    smiles = f["chemrof:smiles_string"]
    molecule = Chem.MolFromSmiles(next(iter(smiles))) if len(smiles) == 1 else None
    if molecule is None or not key:
        reasons.add("structure_unconfirmed")
    else:
        check(Chem.MolToInchiKey(molecule) in key, "structure_serializations_disagree")
        check(
            not any(
                stereo.specified == Chem.StereoSpecified.Unspecified
                for stereo in Chem.FindPotentialStereo(molecule)
            ),
            "chemical_stereochemistry_unspecified",
        )
        check(
            not any(
                atom.GetNumRadicalElectrons() or atom.GetAtomicNum() == 0
                for atom in molecule.GetAtoms()
            ),
            "unspecified_or_open_shell_material",
        )
    if native.get("formula"):
        check(native["formula"] in formula, "provider_formula_disagrees")
    xrefs = {secondary(x) for x in f["oio:hasDbXref"]} - {""}
    matched = {}
    for rev in (PUBLIC, PENDING):
        record = sources[rev].get(owner)
        if not record:
            reasons.add("native_owner_absent")
            continue
        check(
            name in record["names"] and owner_index[rev][name] == {owner},
            "ambiguous_or_unconfirmed_native_name",
        )
        check(
            record["state"] == "MAPPED"
            and record["ontology_id"] == cid
            and record["mapping_quality"] == "EXACT_MATCH"
            and owner_index[rev][cid] == {owner},
            "ambiguous_or_nonexact_native_owner",
        )
        if record["inchi"]:
            check(record["inchi"] in inchi, "native_inchi_disagrees")
        if record["formula"]:
            check(record["formula"] in formula, "native_formula_disagrees")
        for val in sec:
            known = record["secondary"] | xrefs
            family = val.split(":")[0] + ":"
            # An explicitly supplied but undocumented additional ID cannot add support.
            check(
                not (db.xrefs[val] - {cid}) and not (owner_index[rev][val] - {owner}),
                "secondary_recognized_on_other_entity",
            )
            check(
                not ({s for s in known if s.startswith(family)} - {val}),
                "secondary_identifier_disagreement",
            )
            method = [
                source
                for source, ids in (("current_chebi", xrefs), ("native_owner", record["secondary"]))
                if val in ids
            ]
            if method:
                matched.setdefault(val, {})[rev] = method
    supported = {k: v for k, v in sorted(matched.items()) if set(v) == {PUBLIC, PENDING}}
    check(supported, "no_corroborated_second_identifier")
    if reasons:
        result.update(outcome="manual_review", reasons=sorted(reasons))
    else:
        r = exact[0]
        result.update(
            outcome=PROPOSE,
            mim_id=owner,
            chebi_id=cid,
            source_name=native["name"],
            inchikey=next(iter(key)),
            secondary_evidence=supported,
            other_provider_identifiers_without_corroboration=sorted(sec - set(supported)),
            decision_position=int(r["source_position"]),
            decision_row_sha256=r["row_sha256"],
            published_owner_member=r["owner_record"],
            published_owner_sha256=r["owner_record_sha256"],
        )
    return result


def main(args):
    from rdkit import rdBase

    for member, expected in INPUTS.items():
        pin(args.inputs / member, expected)
    pin(args.decisions, DECISIONS)
    pin(args.chebi_db, CHEBI)

    def keyed(name):
        rows = [r for r in tsv((args.inputs / name).read_bytes()) if r["producer"] == "MediaDive"]
        by_id = {r["source_id"]: r for r in rows}
        require(len(by_id) == len(rows) == 1214, "Inconsistent in-build scope")
        return by_id

    intake = keyed("intake/owner-intake.tsv")
    cov = keyed("coverage/material-coverage.tsv")
    require(intake.keys() == cov.keys(), "Source coverage/intake mismatch")
    require(
        sum(r["intake_action"] == "verify_existing_owner" for r in intake.values()) == 374,
        "Unexpected cohort",
    )
    catalog = json.loads((args.inputs / "mediadive-catalog-download.json").read_bytes())
    entries = {source_key(e): e for e in catalog["data"]}
    provider_index = defaultdict(set)
    for e in entries.values():
        if type(e["ChEBI"]) is int:
            target = f"CHEBI:{e['ChEBI']}"
            provider_index["name", norm(e["name"])].add(target)
            for secondary_id in provider_refs(e)[0]:
                provider_index["secondary", secondary_id].add(target)
    require(
        len(entries) == catalog["count"] == len(catalog["data"]) == 1244
        and intake.keys() <= entries.keys(),
        "Catalogue membership mismatch",
    )
    for sid, row in intake.items():
        require(
            row["source_labels"] == cov[sid]["source_labels"]
            and row["source_target_ids"] == cov[sid]["source_target_ids"],
            "Coverage identity differs",
        )
    if args.one:
        require(args.one in intake, "Unknown source ID")
    ids = [args.one] if args.one else sorted(intake, key=lambda k: int(k.split(":")[-1]))
    chosen = [entries[s] for s in ids if intake[s]["intake_action"] == "verify_existing_owner"]
    with sqlite3.connect(
        args.chebi_db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    ) as conn:
        authority = Authority(
            conn,
            {norm(e["name"]) for e in chosen},
            {f"CHEBI:{e['ChEBI']}" for e in chosen},
            set().union(*(provider_refs(e)[0] for e in chosen)),
        )
        owners, indices, rejected, native_pins = corpora(args.mim)
        release, by_owner = release_indexes(tsv(args.decisions.read_bytes()))
        rows = [
            assess(
                intake[s],
                cov[s],
                entries[s],
                (owners, indices, rejected, authority, release, by_owner, provider_index),
            )
            for s in ids
        ]
    proposals = [r for r in rows if r["outcome"] == PROPOSE]
    for r in proposals:
        for rev, field in ((PUBLIC, "published_owner_sha256"), (PENDING, "pending_owner_sha256")):
            raw = git_bytes(args.mim, rev, r["published_owner_member"])
            file_sha = digest(raw)
            if rev == PUBLIC:
                require(file_sha == r[field], "Released record bytes differ")
            obj = yaml.load(raw, Loader=yaml.CSafeLoader)
            require(
                obj["mim_id"] == r["mim_id"] and projection(obj) == owners[rev][r["mim_id"]],
                "Aggregate and native owner identity differ",
            )
            r[field] = file_sha
    if args.canary:
        expect = json.loads((args.canary / "outcomes.json").read_bytes())
        require(len(expect) == 1 and expect[0] in rows, "Canary did not reproduce")
    args.output.mkdir(parents=True, exist_ok=False)
    files = {"outcomes.json": rows, "proposals.json": proposals}
    counts = Counter(r["outcome"] for r in rows)
    cohort = Counter(
        r["outcome"] for r in rows if r["prior_intake_action"] == "verify_existing_owner"
    )
    summary = {
        "rdkit": rdBase.rdkitVersion,
        "catalogue_terms": 1244,
        "in_build": 1214,
        "outside_build": 30,
        "original_verify_existing_owner": 374,
        "assessed_source_ids": len(rows),
        "outcomes": counts,
        "verify_existing_owner_outcomes": cohort,
        "input_sha256": {
            **INPUTS,
            "december_decisions": DECISIONS,
            "chebi_db": CHEBI,
            **native_pins,
        },
        "former_source_decisions_changed": 0,
        "code_sha256": digest(Path(__file__).read_bytes()),
        "authority": "Proposals for independent source review only. Existing formal source decisions remain in force.",
    }
    pins = {}
    for filename, data in files.items():
        p = args.output / filename
        p.write_text(json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
        require(json.loads(p.read_bytes()) == data, "Output did not round-trip")
        pins[filename] = digest(p.read_bytes())
    summary["products"] = pins
    p = args.output / "summary.json"
    p.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    require(json.loads(p.read_bytes()) == summary, "Summary did not round-trip")
    print(json.dumps({"counts": counts, "summary_sha256": digest(p.read_bytes())}, sort_keys=True))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("inputs", "decisions", "chebi-db", "mim", "output"):
        cli.add_argument("--" + flag, required=True, type=Path)
    cli.add_argument("--one", help="Limit to one in-build MediaDive ingredient for a canary.")
    cli.add_argument(
        "--canary", type=Path, help="Require a prior canary outcome to repeat exactly."
    )
    main(cli.parse_args())
