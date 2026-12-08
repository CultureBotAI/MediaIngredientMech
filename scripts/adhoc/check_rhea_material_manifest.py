"""MIM Rhea audit, 2026-12-07. Independently check the portable scalar vocabulary manifest.

Re-derive the complete source key/role hashes, true owner bytes, cross-candidate
aliases and secondary identifiers directly from frozen sources. The result file
contains only chemical identifiers, candidate policy findings, counts and digests.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import yaml

REV = "2d542a71e0fd34309c1345ac48e134a20f0b177e"
TAGS = {"NEW_DISTINCT", "EXISTING_OWNER", "ALREADY_CLASSED"}
COLUMNS = "source_id chebi_id role shortlisted action reason preferred_name formula charge inchikey cas_ids owner_id owner_record_sha256 possible_owner_ids source_evidence_sha256 identity_evidence_sha256".split()


def canonical(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def read(p):
    with p.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def hashfile(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def run(a):
    summary = json.loads((a.input / "summary.json").read_bytes())
    manifest = a.input / "manifest.tsv"
    assert (
        summary["selected_native_revision"] == REV
        and summary["active_owners"] == 3443
        and summary["manifest_sha256"] == hashfile(manifest)
    )
    obs = read(manifest)
    assert len(obs) == summary["outrows"] and list(obs[0]) == COLUMNS
    rows = {r["source_id"]: r for r in obs}
    assert len(rows) == len(obs) and (len(rows) == 15555 if not a.canary else len(rows) == 1)
    rp = a.run / "source-inputs/other.tsv"
    assert hashfile(rp) == "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e"
    original = {r["source_id"]: r for r in read(rp) if r["producer"] == "Rhea"}
    assert len(original) == 15555 and (rows.keys() == original.keys() or a.canary)
    short = a.run / "structure-shortlist-qualified/chebi-review-ids.tsv"
    assert hashfile(short) == "48ea73624726bf830006cd632691d131f93a874b95b9699c87acf6cc0597e381"
    eligible = {
        r["chebi_id"] for r in read(short) if r["evidence_class"] == "biochemical_reaction_input"
    }
    assert len(eligible) == 5685
    owner_paths = {}
    cmd = [
        "git",
        "-C",
        str(a.repo),
        "grep",
        "-z",
        "-I",
        "-o",
        "-E",
        r"^mim_id: MIM:[0-9]{7}$",
        REV,
        "--",
        "data/ingredients",
    ]
    for ent in subprocess.check_output(cmd).splitlines():
        path, v = ent.split(b"\0")
        owner_paths[v.decode().split(" ", 1)[1]] = path.decode()
    assert len(owner_paths) == 3443
    issues = defaultdict(set)
    positives = {r["chebi_id"] for r in rows.values() if r["action"] in TAGS}
    names, keys, registries = defaultdict(set), defaultdict(set), defaultdict(set)
    rowowners = set()
    for sid, r in rows.items():
        init = original[sid]
        assert init["role"] == r["role"] == "reaction_input"
        proof = hashlib.sha256(
            canonical([[init[k] for k in ("role", "source_id", "label", "target_id")]]).encode()
        ).hexdigest()
        assert (
            proof == r["source_evidence_sha256"]
            and r["shortlisted"] == str(sid in eligible).lower()
        )
        if r["action"] not in TAGS:
            assert not r["owner_id"] and not r["owner_record_sha256"]
            continue
        assert sid == r["chebi_id"] == init["target_id"] and init["label"] == r["preferred_name"]
        assert re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", r["inchikey"])
        assert re.fullmatch(r"-?[0-9]+", r["charge"])
        keys[r["inchikey"]].add(sid)
        for rn in json.loads(r["cas_ids"]):
            registries["cas:" + rn].add(sid)
        if r["action"] == "NEW_DISTINCT":
            assert sid in eligible and not json.loads(r["possible_owner_ids"]) and not r["owner_id"]
        else:
            m = r["owner_id"]
            assert json.loads(r["possible_owner_ids"]) == [m]
            raw = subprocess.check_output(["git", "-C", str(a.repo), "show", owner_paths[m]])
            assert hashlib.sha256(raw).hexdigest() == r["owner_record_sha256"]
            record = yaml.load(raw, Loader=yaml.CSafeLoader)
            mapping = record.get("ontology_mapping") or {}
            if (
                record["mapping_status"] != "MAPPED"
                or mapping.get("ontology_id") != sid
                or mapping.get("mapping_quality") != "EXACT_MATCH"
            ):
                issues[sid].add("physical_owner_lacks_current_exact_ontology_mapping")
            if m in rowowners:
                issues[sid].add("same_native_owner_on_two_positive_rows")
            rowowners.add(m)
    for same in keys.values():
        if len(same) > 1:
            for c in same:
                issues[c].add("structure_key_shared_by_positive_source_keys")
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?immutable=1&mode=ro", uri=True) as conn:
        q = "SELECT subject,predicate,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym','oio:hasDbXref') AND value IS NOT NULL"
        for sid, p, v in conn.execute(q):
            if p == "oio:hasDbXref":
                if v.lower() in registries and sid not in registries[v.lower()]:
                    for owner in registries[v.lower()]:
                        issues[owner].add("CAS_on_another_chemical_ontology_ID")
                continue
            if sid in positives:
                k = " ".join(str(v).split())
                names[k.casefold() if len(k) > 3 else k].add(sid)
    for same in names.values():
        if len(same) > 1:
            for c in same:
                issues[c].add("exact_name_or_synonym_shared_with_other_positive")
    output = {
        "manifest_sha256": summary["manifest_sha256"],
        "positive_rows": len(positives),
        "controlled_original_keys_checked": len(rows),
        "documentary_findings": {s: sorted(v) for s, v in sorted(issues.items())},
        "documentary_finding_counts": dict(Counter(v for vs in issues.values() for v in vs)),
        "raw_physical_owner_files_verified": len(rowowners),
        "status": "review_required" if issues else "passed",
    }
    with a.output.open("x", encoding="utf-8") as file:
        json.dump(output, file, sort_keys=True, indent=2)
        file.write("\n")
    assert json.loads(a.output.read_bytes()) == output
    print(canonical({k: v for k, v in output.items() if k != "documentary_findings"}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "run", "input", "output", "chebi"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--canary", action="store_true")
    run(p.parse_args())
