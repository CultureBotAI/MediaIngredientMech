"""Prepare the five held CAS diagnostic claims and the primary review for #1726 (2026-12-09).

Run at the exact acquisition HEAD, with the pinned Claw checkout. The default
checks one selected claim or the full selection without writing. --write saves
immutable claims. --primary additionally saves the author's actual native report.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

REVISION = "783620bbf7b891aca8e849891b40f255c98f6e98"
CLAW = "5669421db46a6e6142479caecd761dc57928ac78"
REPOSITORY = "CultureBotAI/MediaIngredientMech"
ISSUE = "https://github.com/CultureBotAI/MediaIngredientMech/issues/"
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
DECISIONS = "reports/successor_sssom_20261208/december-dispositions.tsv"
CLAIMS = "reports/successor_sssom_20261208/held-cas-diagnostic-claims.json"
REQUEST = "reports/successor_sssom_20261208/held-cas-diagnostic-request.json"
REVIEWS = (
    (
        "20261209T044757Z-successor-five-cas-primary",
        "9d28a6d71faba171a1749b81d18758b817507f8d1d2a52df89fa6fc5b1e772d7",
    ),
    (
        "20261209T045551Z-successor-five-cas-independent",
        "19c82188ce3e5c38f2d81d8688f8fcd92682d705245b66ec7516f39ecede4810",
    ),
)
CHECKSUM = "reports/sssom_completion_20260921/mapping_review/cas-check-digit-evidence.json"
START = "2026-12-09T04:45:29Z"
FINISH = "2026-12-09T04:47:57Z"

# These conclusions concern the complete, frozen rows only. The separate source
# correction and retirement operations for the other two diagnostics are excluded.
CASES = {
    1266: (
        "MIM:0001139",
        "3759-92-1",
        "NCIT:C217928",
        "The owner retains the invalid CAS as a chemical property of furaltadone hydrochloride. The NCIT object does not validate that annotation.",
    ),
    1548: (
        "MIM:0001389",
        "25839-94-0",
        "CHEBI:6109",
        "The sulfate owner and the emitted synonym still carry the transposed CAS. The selection cannot resolve sulfate form, names or selective-agent role.",
    ),
    1841: (
        "MIM:0001639",
        "89471-28-0",
        "cas:89471-28-0",
        "The same invalid number is the owner primary, ontology grounding, chemical property and resolving legacy alias. The ambiguous imported label and checksum supply no verified replacement identity.",
    ),
    1868: (
        "MIM:0001663",
        "79-98-8",
        "CHEBI:17158",
        "The methylglyoxal owner retains the invalid chemical property, which the complete row repeats as a synonym. Its independent ChEBI grounding does not support the erroneous number.",
    ),
    2173: (
        "MIM:0001956",
        "144-62-1",
        "CHEBI:16995",
        "The oxalic acid chemical property and emitted synonym both carry the invalid number. The ChEBI object does not establish this CAS annotation.",
    ),
}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def tables(path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(
            csv.DictReader(
                (line for line in handle if not line.startswith("#")), delimiter="\t", strict=True
            )
        )


def build(root, claw_root, positions):
    expect(git(root, "rev-parse", "HEAD").decode().strip() == REVISION, "wrong acquisition HEAD")
    expect(git(claw_root, "rev-parse", "HEAD").decode().strip() == CLAW, "wrong Claw HEAD")
    tool = "src/kg_microbe_utils/stable_mim.py"
    expect(
        (claw_root / tool).read_bytes() == git(claw_root, "show", f"{CLAW}:{tool}"),
        "Claw implementation changed",
    )
    sys.path.insert(0, str(claw_root / "src"))
    from kg_microbe_utils import stable_mim as claw

    expect(Path(claw.__file__).resolve() == (claw_root / tool).resolve(), "unexpected Claw module")

    evidence = {}

    def committed_hash(path):
        raw = (root / path).read_bytes()
        expect(raw == git(root, "show", f"{REVISION}:{path}"), f"changed source {path}")
        return sha(raw)

    canonical = {"path": CANONICAL, "sha256": committed_hash(CANONICAL)}
    evidence[DECISIONS] = committed_hash(DECISIONS)
    rows = tables(root / CANONICAL)
    decisions = {int(item["source_position"]): item for item in tables(root / DECISIONS)}
    entries = []
    for position in positions:
        mim_id, rn, obj, summary = CASES[position]
        row, decision = rows[position - 1], decisions[position]
        expect(
            (row["subject_id"], row["object_id"], decision["disposition"])
            == (mim_id, obj, "WITHHOLD"),
            f"row or hold changed at {position}",
        )
        expect(
            claw._cas_digest(row) == decision["row_sha256"]
            and decision["subject_id"] == mim_id
            and decision["object_id"] == obj,
            f"decision differs at {position}",
        )
        path = decision["owner_record"]
        owner_hash = committed_hash(path)
        owner = claw.load_owner_record((root / path).read_bytes())
        expect(
            owner_hash == decision["owner_record_sha256"] and owner["mim_id"] == mim_id,
            "wrong native owner",
        )
        expect(
            owner["chemical_properties"]["cas_rn"] == rn
            and owner["identifier"] == owner["ontology_mapping"]["ontology_id"] == obj,
            "current chemical assertions differ",
        )
        expected_tokens = [{"field": "other", "token": "CAS:" + rn}]
        if obj.startswith("cas:"):
            expected_tokens.insert(0, {"field": "object_id", "token": obj})
            expect(obj in owner["legacy_identifiers"], "held primary has a different alias state")
        source_review = "reports/yaml_record_review/" + Path(path).stem + ".md"
        refs = [path, DECISIONS, source_review]
        if position == 1841:
            refs.append(CHECKSUM)
        for name in refs:
            evidence[name] = committed_hash(name)
        entry = {
            "entry_id": "held-cas-" + mim_id.removeprefix("MIM:"),
            "row_position": position,
            "row": row,
            "owner": {"mim_id": mim_id, "path": path, "sha256": owner_hash},
            "invalid_tokens": expected_tokens,
            "action": "RETAIN_INVALID_CAS_WITHHOLD",
            "reason": summary,
            "hold": {
                "issue": ISSUE + ("753" if position == 1841 else "1726"),
                "reason": "Withhold the complete assertion, including every invalid token. "
                + summary,
            },
            "evidence": refs,
        }
        claw._cas_selected(entry, row, mim_id, owner)
        entries.append(entry)
    return {
        "schema_version": 1,
        "capability": "reviewed-invalid-cas-dispositions-v1",
        "scope": "diagnostic_candidate_only",
        "scientific_approval": False,
        "author": "Codex, December held-CAS primary review",
        "head": REVISION,
        "canonical": canonical,
        "source_correction": None,
        "evidence_inputs": evidence,
        "entries": entries,
    }


def save_primary(root, claims, finished):
    sys.path.insert(0, str(root / "scripts"))
    import record_review as native

    entries = claims["entries"]
    targets, evidence, assessments = [], [], []
    for entry in entries:
        tid, owner = entry["entry_id"], entry["owner"]
        payload = json.dumps(
            entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode()
        targets.append(
            {
                "target_id": tid,
                "kind": "snapshot_row",
                "path": CLAIMS,
                "selector": tid,
                "label": f"{owner['mim_id']} to {entry['row']['object_id']}",
                "owner_paths": [
                    {
                        "repository": REPOSITORY,
                        "path": owner["path"],
                        "role": "Current native ingredient owner",
                    }
                ],
                "semantic_digest": {
                    "algorithm": "sha256-canonical-json-v1",
                    "sha256": sha(payload),
                    "description": "Complete diagnostic CAS disposition",
                },
            }
        )
        eid = "owner-" + str(entry["row_position"])
        evidence.append(
            {
                "evidence_id": eid,
                "kind": "record_content",
                "reference": owner["path"],
                "snapshot_sha256": owner["sha256"],
                "accessed_at": finished,
                "locator": f"Permanent owner, active identifiers and chemical property; complete SSSOM position {entry['row_position']}",
                "support": "supports",
                "summary": entry["reason"],
            }
        )
        dimensions = [
            ("cas_disposition", entry["action"], "Full historical row retained in diagnostic data"),
            (
                "diagnostic_scope",
                "diagnostic_candidate_only",
                "Scoped CAS claim at the acquired revision",
            ),
            ("hold_disposition", "WITHHOLD", "Complete row must be withheld from supported output"),
        ]
        assessments.append(
            {
                "assessment_id": "assessment-" + tid,
                "area": "identity",
                "topic": "Retention of the full invalid-CAS assertion under mandatory WITHHOLD",
                "outcome": "supported",
                "summary": entry["reason"],
                "target_ids": [tid],
                "evidence_ids": [eid],
                "dimensions": [
                    {"name": name, "value": value, "definition": definition, "evidence_ids": [eid]}
                    for name, value, definition in dimensions
                ],
            }
        )
    selected = [item["target_id"] for item in targets]
    policy = [
        "MAPPING_SEMANTICS.md",
        "scripts/record_review.py",
        "schema/record_review.yaml",
        "docs/REVIEWED_INVALID_CAS_DIAGNOSTICS.md",
    ]
    source = native.inspect_source(root, targets, [CANONICAL, *claims["evidence_inputs"], *policy])[
        "source"
    ]
    review = {
        "schema_version": "1.0.0",
        "review_id": finished.translate(str.maketrans("", "", ":-"))
        + "-successor-five-cas-primary",
        "kind": "batch",
        "repository": REPOSITORY,
        "title": "Five complete held CAS assertions in the December MIM successor",
        "started_at": START,
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex, primary reviewer of the December five held CAS assertions",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "Authored the scoped claims and assessed their current owner and row evidence.",
        },
        "skill": "review-sssom-output",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "native_verdict": "Retain all five exact historical rows under mandatory WITHHOLD.",
        "scientific_review": True,
        "summary": "Four rows contain invalid CAS annotations on an ontology-grounded subject. A fifth carries the invalid accession both as the mapping object and as an annotation.",
        "source": source,
        "scope": {
            "description": "Current validity of five diagnostic retention actions.",
            "selection": "The five retained historical CAS claims identified in issue 1726.",
            "coverage": "full",
            "population_size": len(entries),
            "reviewed_target_ids": selected,
            "exclusions": [
                {
                    "target": "Two CAS withdrawals and all other mappings",
                    "reason": "The withdrawals require a genuine selected correction endpoint covering the candidate and a separate full-set assessment.",
                }
            ],
        },
        "targets": targets,
        "evidence": evidence,
        "assessments": assessments,
        "checks": [
            {
                "check_id": "canonical-owner-and-hold",
                "name": "Complete row, owner, disposition and invalid-token validation",
                "required": True,
                "status": "passed",
                "target_ids": selected,
                "evidence_ids": [item["evidence_id"] for item in evidence],
                "summary": "Checked each row and owner against the December decision and Git bytes, then ran the pin-verified Claw diagnostic selector on every complete row.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "These assessments authorize only complete-row diagnostic retention at the acquired candidate. They cannot authorize replacement CAS numbers or a supported contribution to KG-Microbe.",
            "The full seven-entry diagnostic set requires its own exact native review pair and current source endpoint. This scoped report cannot be extended by appending two entries.",
        ],
        "links": [ISSUE + "1726", ISSUE + "753"],
    }
    dest = root / native.REPORT_ROOT / review["review_id"] / "review.yaml"
    if not dest.parent.exists():
        dest = native.save_review(root, review)
    expect(
        native.read_review(root, str(dest.relative_to(root))) == review, "native readback differs"
    )
    print(dest.relative_to(root))


def bind_reports(root, claims):
    """Bind this exact pair, then use Claw's real capture and evidence validators."""
    from kg_microbe_utils import stable_mim as claw

    sys.path.insert(0, str(root / "scripts"))
    import record_review as native

    reports, inputs = [], {}
    for name, pin in REVIEWS:
        path = Path(native.REPORT_ROOT) / name / "review.yaml"
        expect(sha((root / path).read_bytes()) == pin, f"unexpected report {name}")
        report = native.read_review(root, str(path))
        reports.append({"path": str(path), "sha256": pin})
        for item in report["source"]["inputs"]:
            expect(
                inputs.setdefault(item["path"], item["sha256"]) == item["sha256"],
                "review input conflict",
            )
        md = str(path.with_name("review.md"))
        inputs[md] = sha((root / md).read_bytes())
    request = {
        "schema_version": 1,
        "capability": claims["capability"],
        "claims": {"path": CLAIMS, "sha256": sha((root / CLAIMS).read_bytes())},
        "reviews": reports,
        "review_inputs": inputs,
    }
    path = root / REQUEST
    raw = json_bytes(request)
    pin = sha(raw)
    paths, captured = claw.cas_disposition_inputs(root, path, raw, pin)
    expect(captured == request, "native captured request differs")
    snapshot = {p: raw if p == path else p.read_bytes() for p in paths}
    proof = claw.cas_disposition_evidence(root, path, raw, pin, snapshot, REVISION)
    expect(
        proof["content"] == claims and not proof["scientific_approval_added"],
        "unexpected diagnostic scope",
    )
    if not path.exists():
        with path.open("xb") as handle:
            handle.write(raw)
    expect(path.read_bytes() == raw, "persisted paired request differs")
    print(f"{len(proof['reviewer_identities'])} paired native reviews, request SHA-256 {pin}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--claw", required=True, type=Path)
    parser.add_argument("--position", type=int, choices=CASES)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--primary", action="store_true", help="replay the original dated primary")
    parser.add_argument("--bind", action="store_true", help="verify and bind the exact native pair")
    args = parser.parse_args()
    root = args.root.resolve()
    if args.position and (args.write or args.primary or args.bind):
        parser.error("persist only the complete five-claim selection")
    claims = build(root, args.claw.resolve(), [args.position] if args.position else CASES)
    raw = json_bytes(claims)
    if args.write or args.primary or args.bind:
        path = root / CLAIMS
        if not path.exists():
            with path.open("xb") as handle:
                handle.write(raw)
        expect(path.read_bytes() == raw, "existing immutable claims differ")
    print(f"{len(claims['entries'])} claims, SHA-256 {sha(raw)}")
    if args.primary:
        save_primary(root, claims, FINISH)
    if args.bind:
        bind_reports(root, claims)


if __name__ == "__main__":
    main()
