"""Reproduce the independent December successor CAS retention review for #1726.

2026-12-09. Reads the exact acquired candidate and five new retention claims.
Outputs independent checks or, with --save-at, the native scientific review
content. The review's only conclusion is that five whole rows must stay held.
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import yaml

REPORT = "reports/successor_sssom_20261208"
CLAIMS = f"{REPORT}/held-cas-diagnostic-claims.json"
REVIEW = f"{REPORT}/mapping-review.json"
DISPOSITIONS = f"{REPORT}/december-dispositions.tsv"
CLAIMS_SHA = "4e0fee5876fc13c9fc14e3e722303d8216a7b29ca3ca10461da36e0da31e6fcd"
CURRENT_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
REPO = "CultureBotAI/MediaIngredientMech"
POLICY = ("MAPPING_SEMANTICS.md", "scripts/record_review.py", "schema/record_review.yaml")
ASSESSMENTS = {
    "MIM:0001139": "The current hydrochloride record grounds to NCIT:C217928. The prior review records that its CAS lookup found no PubChem CID. The invalid CAS annotation still occupies the entire alias cell and the current record repeats it. Retain the whole row under hold.",
    "MIM:0001389": "The owner and object identify kanamycin A sulfate. The archived ChEBI cross-reference differs by transposed digits from the exported CAS, which fails its check digit. The remaining sulfate aliases do not make the complete assertion suitable for release.",
    "MIM:0001639": "The invalid CAS is the exact object and the alias. The native primary identifier, grounding and chemical property repeat the same string. The older favorable review accepted that internal agreement and describes skipping direct CAS validation. Independent arithmetic and the later archived calculation refute the identifier. Retain the material's permanent MIM identity and the whole-row hold.",
    "MIM:0001663": "Methylglyoxal has a ChEBI grounding and a 2-Oxopropanal synonym. The exported CAS begins with 79 and fails its check digit. The earlier structure and database review reports a different CAS beginning with 78. Approve only diagnostic retention of the unchanged row.",
    "MIM:0001956": "The owner grounds oxalic acid to CHEBI:16995. The only exported alias contains an invalid CAS ending in 1. The earlier ChEBI record review reports an accession ending in 7. The candidate repeats the rejected number and remains withheld.",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return sha(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    )


def selected_bytes(path, digest):
    raw = path.read_bytes()
    require(sha(raw) == digest, f"Input digest mismatch: {path}")
    return raw


def inspect_case(root, entry, canonical, current, previous):
    pos = entry["row_position"]
    mid = entry["owner"]["mim_id"]
    row = canonical[pos - 1]
    now, old = current[pos - 1], previous[pos - 1]
    require(entry["action"] == "RETAIN_INVALID_CAS_WITHHOLD" and row == entry["row"], mid)
    require(row["subject_id"] == mid and row["predicate_id"] == "skos:exactMatch", mid)
    for decision in (now, old):
        require(int(decision["source_position"]) == pos, mid)
        require(
            decision["disposition"] == "WITHHOLD" and decision["row_sha256"] == fingerprint(row),
            mid,
        )
    path = entry["owner"]["path"]
    require(path == now["owner_record"] == old["owner_record"], mid)
    owner = yaml.safe_load(selected_bytes(root / path, entry["owner"]["sha256"]))
    require(
        owner["mim_id"] == mid
        and owner["identifier"] == owner["ontology_mapping"]["ontology_id"] == row["object_id"],
        mid,
    )
    rn = owner["chemical_properties"]["cas_rn"]
    hits = []
    for field in ("object_id", "other", "xref"):
        for token in row.get(field, "").split("|"):
            if token.casefold().startswith("cas:"):
                require(token[4:] == rn, f"Unexpected CAS literal at {mid}")
                hits.append({"field": field, "token": token})
    require(hits and hits == entry["invalid_tokens"], mid)
    body, check = rn.rsplit("-", 1)
    digits = list(map(int, body.replace("-", "")))
    total = sum(weight * digit for weight, digit in enumerate(digits[::-1], 1))
    require(int(check) != total % 10, f"CAS now passes its checksum at {mid}")
    return f"Position {pos}, CAS {rn}: weighted sum {total}, calculated digit {total % 10}, stored digit {check}."


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--only-owner", choices=ASSESSMENTS)
    group.add_argument("--save-at", help="UTC completion time of the original independent review")
    args = parser.parse_args()
    root = args.root.resolve()
    sys.path.insert(0, str(root / "scripts"))
    import record_review as native

    claims = json.loads(selected_bytes(root / CLAIMS, CLAIMS_SHA))
    current = json.loads(selected_bytes(root / REVIEW, CURRENT_SHA))["decisions"]
    require({e["owner"]["mim_id"] for e in claims["entries"]} == ASSESSMENTS.keys(), "Case set")
    for path, digest in claims["evidence_inputs"].items():
        selected_bytes(root / path, digest)
    source = claims["canonical"]["path"]
    raw = selected_bytes(root / source, claims["canonical"]["sha256"])
    lines = raw.decode().splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if not line.startswith("#"))
    canonical = list(csv.DictReader(lines[start:], delimiter="\t", strict=True))
    with (root / DISPOSITIONS).open(newline="") as stream:
        previous = list(csv.DictReader(stream, delimiter="\t", strict=True))
    targets, evidence, checks, assessments = [], [], [], []
    for entry in claims["entries"]:
        mid, tid = entry["owner"]["mim_id"], entry["entry_id"]
        if args.only_owner and mid != args.only_owner:
            continue
        arithmetic = inspect_case(root, entry, canonical, current, previous)
        print(mid, arithmetic)
        if not args.save_at:
            continue
        ids = []
        for i, path in enumerate(entry["evidence"]):
            eid = f"ref-{entry['row_position']}-{i}"
            ids.append(eid)
            evidence.append(
                {
                    "evidence_id": eid,
                    "kind": "record_content" if path.endswith(".yaml") else "prior_review",
                    "reference": path,
                    "snapshot_sha256": claims["evidence_inputs"][path],
                    "accessed_at": args.save_at,
                    "locator": f"{mid}, full historical row {entry['row_position']}",
                    "support": (
                        "context_only"
                        if path.startswith("reports/yaml_record_review/")
                        else "supports"
                    ),
                    "summary": f"Evidence read when reassessing diagnostic retention. {arithmetic}",
                }
            )
        targets.append(
            {
                "target_id": tid,
                "kind": "snapshot_row",
                "path": CLAIMS,
                "selector": tid,
                "label": mid,
                "owner_paths": [
                    {
                        "repository": REPO,
                        "path": entry["owner"]["path"],
                        "role": "Current MIM record",
                    }
                ],
                "semantic_digest": {
                    "algorithm": "sha256-canonical-json-v1",
                    "sha256": fingerprint(entry),
                    "description": "Complete diagnostic CAS disposition",
                },
            }
        )
        checks.append(
            {
                "check_id": f"check-{tid}",
                "name": "Independent CAS checksum and two complete withheld-row comparisons",
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ids,
                "summary": arithmetic,
            }
        )
        dimensions = [
            ("cas_disposition", entry["action"], "Retain the original diagnostic row"),
            ("hold_disposition", "WITHHOLD", "Entire row excluded from supported mappings"),
            (
                "diagnostic_scope",
                "diagnostic_candidate_only",
                "Decision limited to this input acquisition",
            ),
        ]
        assessments.append(
            {
                "assessment_id": f"review-{tid}",
                "area": "identity",
                "topic": "Eligibility for diagnostic retention",
                "outcome": "supported",
                "summary": ASSESSMENTS[mid],
                "target_ids": [tid],
                "evidence_ids": ids,
                "dimensions": [
                    {"name": n, "value": v, "definition": d, "evidence_ids": ids}
                    for n, v, d in dimensions
                ],
            }
        )
    if args.save_at:
        snapshot = native.inspect_source(
            root,
            targets,
            [
                source,
                REVIEW,
                *claims["evidence_inputs"],
                *POLICY,
                "docs/REVIEWED_INVALID_CAS_DIAGNOSTICS.md",
            ],
        )
        require(snapshot["source"]["git_revision"] == claims["head"], "Wrong acquisition")
        rid = (
            args.save_at.translate(str.maketrans("", "", ":-")) + "-successor-five-cas-independent"
        )
        review = {
            "schema_version": "1.0.0",
            "review_id": rid,
            "kind": "batch",
            "repository": REPO,
            "title": "Independent assessment of five successor invalid-CAS holds",
            "started_at": "2026-12-09T04:54:21Z",
            "finished_at": args.save_at,
            "reviewer": {
                "identity": "Codex, independent December CAS hold reviewer",
                "kind": "agent",
                "independence": "independent",
                "independence_basis": "I performed the earlier whole-table comparison. A separate reviewer authored the five claims and their primary report. I checked the full source and reviewed the conflicting record evidence independently.",
            },
            "skill": "lbnl-mech-record-review",
            "completion": "completed",
            "verdict": "pass_with_limitations",
            "scientific_review": True,
            "native_verdict": "Require WITHHOLD for each complete diagnostic row.",
            "source": snapshot["source"],
            "summary": "Four rows export an invalid CAS alias on an ontology-grounded assertion. One uses the invalid CAS as both its identity target and alias.",
            "scope": {
                "description": "Whole-row diagnostic retention for five withheld assertions",
                "selection": "Five CAS holds in the December claims",
                "coverage": "full",
                "population_size": 5,
                "reviewed_target_ids": [t["target_id"] for t in targets],
                "exclusions": [
                    {
                        "target": "The two CAS retirements",
                        "reason": "Their native source-correction endpoint requires separate evidence.",
                    }
                ],
            },
            "targets": targets,
            "checks": checks,
            "assessments": assessments,
            "evidence": evidence,
            "findings": [],
            "actions": [],
            "limitations": [
                "This review concerns diagnostic retention. Mapping support, replacement CAS assignments and publication require separate decisions."
            ],
        }
        dest = native.save_review(root, review, root / "schema/record_review.yaml")
        require(
            native.read_review(
                root, str(dest.relative_to(root)), root / "schema/record_review.yaml"
            )
            == review,
            "Saved review differs",
        )
        print(dest)


if __name__ == "__main__":
    main()
