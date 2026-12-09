"""Reproduce three held ontology corrections for MIM #1727, 2026-12-09.

Read the December source/review and the archived November generation and
completed publication. Write a trial SSSOM and a position-indexed audit. No
release decisions or source files are written.
"""

import argparse
import json
import os
import tempfile
from collections import Counter
from pathlib import Path

import yaml
from project_successor_rejected_aliases import (
    REPORT,
    REVIEW_SHA,
    ROOT,
    SOURCE,
    SOURCE_SHA,
    canonical,
    checked_bytes,
    project,
    require,
    row_sha256,
    sha,
)

CASES = {
    1569: ("MIM:0001410", "NCIT:C87433", 1770),
    2305: ("MIM:0002076", "CHEBI:131525", 2597),
    2394: ("MIM:0002144", "CHEBI:201718", 2691),
}
APPLICATION = "e84b0d75bd512ff417c04aa384542f8686ee41f876b40f035004d70a44a1dfbe"
ALIAS_TRIAL = "00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b"


PREPARED = "current-stable-publication-prepared-7bcc-20261128-v1"
GENERATED = "current-stable-sssom-generated-7bcc5a5b-20261127-v1"
ARCHIVED_PATHS = {
    "application.json": "current-stable-publication-applied-7bcc-20261128-v1/application.json",
    "prepared-manifest.json": f"{PREPARED}/manifest.json",
    "ACCEPTANCE.json": "current-stable-publication-acceptance-7bcc-20261128-v1/ACCEPTANCE.json",
    "REQUEST.json": "current-stable-publication-request-7bcc-20261128-v1/REQUEST.json",
    "assessed-selection.json": "current-full-publication-final-inputs-7bcc-20261128-v1/inputs/assessed-selection.json",
    "publication.json": f"{PREPARED}/candidate/mappings/stable_sssom_publication.json",
    "applied.sssom.tsv": f"{PREPARED}/candidate/mappings/ingredient_mappings.sssom.tsv",
    "generation.json": f"{GENERATED}/generation.json",
    "candidate.sssom.tsv": f"{GENERATED}/candidate.sssom.tsv",
}


def load_publication(directory):
    original_layout = (directory / ARCHIVED_PATHS["application.json"]).is_file()

    def payload(name, digest):
        return checked_bytes(
            directory / (ARCHIVED_PATHS[name] if original_layout else name), digest
        )

    def read(name, digest):
        return json.loads(payload(name, digest))

    application = read("application.json", APPLICATION)
    require(
        application["state"] == "COMPLETE" and not application["recovery_required"],
        "Historical apply is incomplete",
    )
    manifest = read("prepared-manifest.json", application["manifest"]["sha256"])
    acceptance = read("ACCEPTANCE.json", application["acceptance"]["sha256"])
    require(
        acceptance["manifest_sha256"] == application["manifest"]["sha256"],
        "Acceptance references another preparation",
    )
    outputs = manifest["outputs"]
    require(
        outputs
        == application["outputs"]
        == {op["path"]: op["sha256"] for op in application["completed_operations"]},
        "Historical publication outputs differ",
    )
    request = read("REQUEST.json", manifest["request"]["sha256"])
    selection = read("assessed-selection.json", request["selection"]["sha256"])
    publication = read("publication.json", outputs["mappings/stable_sssom_publication.json"])
    require(
        publication["selection"] == selection
        and publication["reviews"] == request["reviews"]
        and publication["ordinary_release_review_required"],
        "Unrelated scientific selection",
    )
    generation = read("generation.json", outputs["mappings/stable_sssom_generation.json"])
    (generated_digest,) = [a["sha256"] for a in generation["artifacts"] if a["role"] == "sssom"]
    require(
        generation["source_revisions"]["mim"] == request["head"] == manifest["head"],
        "Generation and assessed publication used different sources",
    )
    generated = canonical(payload("candidate.sssom.tsv", generated_digest))[1]
    applied_digest = outputs["mappings/ingredient_mappings.sssom.tsv"]
    require(
        publication["artifacts"]["mappings/ingredient_mappings.sssom.tsv"] == applied_digest,
        "Publication identifies another applied SSSOM",
    )
    _, applied, literals = canonical(payload("applied.sssom.tsv", applied_digest))
    return manifest, selection["rows"], generated, applied, literals


def assess(directory, positions):
    manifest, selection, generated, applied, applied_text = load_publication(directory)
    review = json.loads(checked_bytes(REPORT / "mapping-review.json", REVIEW_SHA))
    decisions = review["decisions"]
    source_header, source_rows, source_literals = canonical(checked_bytes(SOURCE, SOURCE_SHA))
    aliases, _ = project(None)
    require(sha(aliases) == ALIAS_TRIAL, "Alias trial differs")
    header, rows, literals = canonical(aliases)
    require(
        header == source_header and len(rows) == len(decisions) == 9620,
        "Unexpected source inventory",
    )
    initial_literals = tuple(literals)
    audit = []
    for pos in positions:
        subject, target, historical_pos = CASES[pos]
        before = rows[pos - 1]
        decision = decisions[pos - 1]
        require(
            decision["source_position"] == pos
            and decision["disposition"] == "WITHHOLD"
            and decision["row_sha256"] == row_sha256(before)
            and before == source_rows[pos - 1]
            and before["subject_id"] == subject,
            f"December row or disposition changed at {pos}",
        )
        path = decision["owner_record"]
        owner_sha = review["record_inputs"][path]
        owner = yaml.safe_load(checked_bytes(ROOT / path, owner_sha))
        (selected,) = [s for s in selection if s["candidate_position"] == historical_pos]
        require(
            selected["owner"] == path
            and manifest["owners"][path] == selected["owner_sha256"] == owner_sha
            and owner["mim_id"] == subject
            and owner["identifier"] == target,
            f"Historical and December owners differ at {pos}",
        )
        corrected = generated[historical_pos - 1]
        (idx,) = [
            i
            for i, row in enumerate(applied)
            if (row["subject_id"], row["object_id"]) == (subject, target)
        ]
        require(
            list(corrected) == list(before)
            and corrected == selected["candidate_row"] == selected["proposed_row"] == applied[idx]
            and corrected["predicate_id"] == "skos:exactMatch"
            and corrected["subject_label"] == owner["preferred_term"]
            and not corrected["validation_method"],
            f"Unverified corrected row at {pos}",
        )
        literals[pos - 1] = applied_text[idx]
        rows[pos - 1] = corrected
        audit.append(
            {
                "december_position": pos,
                "subject": subject,
                "owner": path,
                "owner_sha256": owner_sha,
                "old_object": before["object_id"],
                "old_predicate": before["predicate_id"],
                "proposed_object": target,
                "proposed_predicate": corrected["predicate_id"],
                "old_row_sha256": row_sha256(before),
                "proposed_row_sha256": row_sha256(corrected),
                "historical_candidate_position": historical_pos,
                "historical_applied_position": idx + 1,
                "historical_installation_decision": selected["disposition"],
                "changed_columns": [key for key in before if before[key] != corrected[key]],
                "december_release_disposition": decision["disposition"],
            }
        )
    trial = (header + "".join(literals)).encode()
    require(canonical(trial)[1] == rows, "Trial row serialization differs")
    changed = {
        i for i, (a, b) in enumerate(zip(initial_literals, literals, strict=True), 1) if a != b
    }
    require(changed == set(positions), "Trial changed an unselected row")
    dispositions = Counter(d["disposition"] for d in decisions)
    require(
        dispositions == {"SUPPORTED": 8312, "WITHHOLD": 1308}, "December disposition totals differ"
    )
    for i, decision in enumerate(decisions):
        if decision["disposition"] == "SUPPORTED" or i + 1 in (1570, 1571, 2306, 2307, 2395, 2396):
            require(source_literals[i] == literals[i], f"Protected row changed at {i + 1}")
    return trial, {
        "scope": "held canonical trial; no current release or installation decision added",
        "december_canonical_sha256": SOURCE_SHA,
        "december_review_sha256": REVIEW_SHA,
        "alias_trial_sha256": ALIAS_TRIAL,
        "historical_application_sha256": APPLICATION,
        "trial_sha256": sha(trial),
        "original_review_counts": dict(dispositions),
        "corrections": audit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    parser.add_argument("--only-position", type=int, choices=CASES)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    dest = args.output.absolute()
    require(not dest.exists(), "Choose a fresh output directory")
    trial, audit = assess(args.evidence_dir, [args.only_position] if args.only_position else CASES)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "products"
        stage.mkdir()
        (stage / "trial.sssom.tsv").write_bytes(trial)
        (stage / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
        os.rename(stage, dest)
    print(audit["trial_sha256"])


if __name__ == "__main__":
    main()
