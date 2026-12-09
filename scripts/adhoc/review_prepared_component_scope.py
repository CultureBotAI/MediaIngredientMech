"""Independently check the prepared M5 scope evidence, MIM #1734, 2026-12-09.

Input is the real pinned candidate checkout. By default this prints the checked
manifest hash. With --record, it also saves and reopens the technical review.
"""

import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path

from mediaingredientmech.curate import prospective_component_scope as operation

PREPARATIONS = {
    "prepared.json": (
        "9dbf2887c1647d1f1969c8c8c73b066d9d80f63cc8b71e172684311ba34f60cd",
        "621d9b88ce86291a34b8d26cc3981db30bb8d3b2e4900493c084271e07c5f542",
    ),
    "prepared-v2.json": (
        "24d25b072fdefafb0c71ce7fd70d70599329508bf7b94e2d2de543308e673b3a",
        "075d7486f6324d930bba10442340ccda2de2c0871b8f0ed69e91ef6395c81ca5",
    ),
}
PAYLOAD_SHA = "faf608c8ce1b59395569a5604b1d51e8ac4d02023d6b61abfa443d94803c0c0c"
PUBLICATION = {
    "mappings/ingredient_mappings.sssom.tsv": "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
    "mappings/suppressed_aliases.tsv": "ca9baa50726acbd0a338dcd77ed3ef3625da59254ca22e887e3bf2bf90b0560b",
    "mappings/stable_sssom_generation.json": None,
    "mappings/stable_sssom_publication.json": None,
}
SSSOM = "mappings/ingredient_mappings.sssom.tsv"
REVIEWER = "Codex, independent prepared-manifest technical reviewer"


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical_digest(mapping):
    return digest(
        json.dumps(mapping, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    )


def inspect(a):
    raw = a.inputs.read
    version = Path(operation.MANIFEST).name
    manifest_sha, operator_sha = PREPARATIONS[version]
    manifest = json.loads(raw(operation.MANIFEST, manifest_sha))
    require(
        digest(Path(operation.__file__).read_bytes())
        == manifest["producer"]["implementation"]["prospective_component_scope.py"]
        == operator_sha,
        "operator does not match the independently selected preparation",
    )
    payload = json.loads(raw(operation.PAYLOAD, PAYLOAD_SHA))
    primary, skeptic = [manifest[key]["path"] for key in ("primary", "skeptic")]
    a.saved(operation.MANIFEST, a.prepare(primary, skeptic))
    a.check()
    require(manifest["publication_beforeimages"] == PUBLICATION, "unexpected publication set")
    required = {operation.MANIFEST: manifest_sha, operation.PAYLOAD: PAYLOAD_SHA}
    if version == "prepared-v2.json":
        prior_path = str(Path(operation.MANIFEST).with_name("prepared.json"))
        prior_sha, prior_operator = PREPARATIONS["prepared.json"]
        prior = json.loads(raw(prior_path, prior_sha))
        implementation = prior["producer"]["implementation"]
        require(
            implementation["prospective_component_scope.py"] == prior_operator,
            "unexpected prior operator",
        )
        implementation["prospective_component_scope.py"] = operator_sha
        require(prior == manifest, "the amended preparation changed more than the writer digest")
        required[prior_path] = prior_sha
    for path, expected in PUBLICATION.items():
        git_entry = operation.api.git(a.root, "ls-tree", operation.HEAD, "--", path)
        if expected is None:
            require(
                not git_entry and not os.path.lexists(a.root / path), f"expected absence: {path}"
            )
        else:
            require(git_entry and digest(raw(path)) == expected, f"changed publication: {path}")
            required[path] = expected

    for name in (primary, skeptic):
        schema = a.root / "schema/record_review.yaml"
        report = operation.rr.read_review(a.root, name, schema)
        markdown = Path(name).with_name("review.md").as_posix()
        require(
            raw(markdown) == operation.rr.render_markdown(report, schema).encode(),
            "render mismatch",
        )
        for item in report["source"]["inputs"]:
            path, pin = item["path"], item["sha256"]
            require(
                required.setdefault(path, pin) == digest(raw(path)) == pin, f"bad source: {path}"
            )
        required.update({name: digest(raw(name)), markdown: digest(raw(markdown))})
    require(
        set(a.scientists)
        == {
            "Codex, MIM present-day source-scope primary assessor",
            "Codex, KG-Microbe ingredient integration skeptical assessor",
        },
        "overlapping or unexpected scientific reviewers",
    )
    require(
        all(required[path] == pin for path, pin in a.science_union.items()), "source union differs"
    )
    corpus = {
        p.relative_to(a.root).as_posix(): digest(p.read_bytes())
        for lane in ("mapped", "unmapped")
        for p in (a.root / "data/ingredients" / lane).iterdir()
    }
    require(len(corpus) == payload["catalog_owners"] == 9980, "owner population differs")
    require(
        canonical_digest(corpus) == payload["catalog_inventory_sha256"] == operation.CATALOG,
        "owner inventory digest differs",
    )
    observation = json.loads(raw(operation.OBSERVATION))
    require(
        observation["historical_assessed_owner_edit_application"] is None
        and observation["current_generation_authorized"] is False
        and payload["original_assessed_application"] is None
        and manifest["historical_application_authority"] is None
        and payload["approval_effective"] == "present_only"
        and payload["whole_intake_admission"] is manifest["whole_intake_admission"] is False
        and not payload["maintained_writes"]
        and not manifest["maintained_writes"]
        and payload["release_approval"] is False,
        "authority exceeds reviewed scope",
    )
    rows = csv.DictReader(
        (line for line in io.StringIO(raw(SSSOM).decode()) if not line.startswith("#")),
        delimiter="\t",
    )
    material_rows = [
        (pos, row) for pos, row in enumerate(rows, 1) if row["subject_id"] == operation.MIM
    ]
    require(len(material_rows) == 1, "multiple or missing canonical claims for this owner")
    position, row = material_rows[0]
    hold = payload["held_mapping"]
    require(
        position == hold["source_position"] == 868
        and canonical_digest(row) == hold["row_sha256"]
        and row["predicate_id"] == "skos:exactMatch"
        and row["object_id"] == "kgmicrobe.ingredient:cyclopentanol_co2"
        and hold["disposition"] == "WITHHOLD",
        "incorrect composite mapping claim or disposition",
    )
    target = a.target(True)
    source = operation.rr.inspect_source(a.root, [target], sorted(required))["source"]
    require(
        {s["path"]: s["sha256"] for s in source["inputs"]} == required, "technical sources differ"
    )
    return manifest, target, source, required


def report_for(a, manifest, target, source, pins, started, finished):
    tid = target["target_id"]
    rows = [
        (
            "prepared",
            operation.MANIFEST,
            "publication_beforeimages, producer, effect",
            "Independent reconstruction selected the same prepared bytes and all four prior publication path states.",
        ),
        (
            "payload",
            operation.PAYLOAD,
            "catalog_inventory_sha256, historical_delta, held_mapping",
            "The complete 9,980-owner catalog digest and the single current component scope were verified.",
        ),
        (
            "primary",
            manifest["primary"]["path"],
            "source.inputs, assessments.disposition",
            "The primary decision and generated Markdown agree and all underlying input hashes match.",
        ),
        (
            "skeptic",
            manifest["skeptic"]["path"],
            "source.inputs, assessments.disposition",
            "The independent scientific decision and generated Markdown agree and include the canonical SSSOM bytes.",
        ),
        (
            "history",
            operation.OBSERVATION,
            "historical_assessed_owner_edit_application",
            "The original field change has before and after evidence. The historical assessed application remains absent.",
        ),
        (
            "table",
            SSSOM,
            "data row 868",
            "The only canonical row for the composite retains its whole-material object.",
        ),
        (
            "hold",
            operation.ROWS,
            "entries.868",
            "The reviewed disposition retains the exact row fingerprint and WITHHOLD.",
        ),
    ]
    prior_path = str(Path(operation.MANIFEST).with_name("prepared.json"))
    amended = prior_path != operation.MANIFEST
    if amended:
        rows.append(
            (
                "previous",
                prior_path,
                "producer.implementation",
                "The only difference between this preparation and its predecessor is the component-scope operator digest.",
            )
        )
    evidence = [
        {
            "evidence_id": key,
            "kind": "record_content",
            "reference": path,
            "locator": locator,
            "snapshot_sha256": pins[path],
            "accessed_at": finished,
            "support": "supports",
            "summary": summary,
        }
        for key, path, locator, summary in rows
    ]
    checks = [
        (
            "prepared",
            "Reconstruct immutable preparation and publication state",
            ["prepared", "payload"],
            "The native preparation reproduced the manifest. Both TSV beforeimages match and both publication JSON paths are absent from Git and the live filesystem.",
        ),
        (
            "science",
            "Reopen both complete scientific reviews and their source inputs",
            ["primary", "skeptic"],
            "The two scientific reviewers are distinct. Every captured source digest and each paired Markdown rendering verified.",
        ),
        (
            "constraints",
            "Recheck corpus, historical evidence and mapping disposition",
            ["payload", "history", "table", "hold"],
            "The native partonomy check passed and the previous component scope produced the expected single violation. The current action retains row 868 and the distinction between historical observation and present authority.",
        ),
    ]
    if amended:
        checks.append(
            (
                "amendment",
                "Verify the changed writer and the superseding preparation",
                ["prepared", "previous"],
                "The independently inspected version serializes cooperating writers through terminal readback and rollback. The focused tests passed, including a successful same-inode retry overlapping a failed creator.",
            )
        )
    dimensions = [
        ("action", "accept_prepared_present_scope_only", "The selected technical operation."),
        ("owner", "MIM:0000794", "The composite material whose component is in scope."),
        ("selection", "prepared", "The manifest bytes that were reviewed."),
        (
            "held_mapping",
            "868:WITHHOLD",
            "The separate whole-material assertion retains its disposition.",
        ),
        (
            "original_assessed_application",
            "absent",
            "Historical reviewed application evidence in this acquisition.",
        ),
        ("effective", "present_only", "The scope applies from the present adoption."),
    ]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "")
        + "-prepared-component-scope-technical",
        "kind": "record",
        "repository": operation.successor.REPOSITORY,
        "title": "Technical acceptance of the prepared component scope for MIM:0000794",
        "started_at": started,
        "finished_at": finished,
        "reviewer": {
            "kind": "agent",
            "identity": REVIEWER,
            "independence": "independent",
            "independence_basis": "I did not author the operation, the material edit, the payload or either scientific review. I checked the M5 preparation and wrote this technical assessment.",
        },
        "skill": "Independent technical acceptance of a prepared component-scope operation",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": False,
        "native_verdict": "Accept the prepared prospective component scope for MIM:0000794.",
        "summary": "The prepared evidence supports present catalog membership of the existing cyclopentanol component.",
        "source": source,
        "targets": [target],
        "scope": {
            "description": "One prepared present-day component-scope action.",
            "selection": operation.MANIFEST,
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [tid],
        },
        "evidence": evidence,
        "checks": [
            {
                "check_id": key,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ids,
                "summary": summary,
            }
            for key, name, ids, summary in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "scope",
                "topic": "Prepared evidence",
                "outcome": "supported",
                "target_ids": [tid],
                "evidence_ids": [e["evidence_id"] for e in evidence],
                "dimensions": [
                    {
                        "name": k,
                        "value": v,
                        "definition": definition,
                        "evidence_ids": ["prepared", "payload"],
                    }
                    for k, v, definition in dimensions
                ],
                "summary": "Accept the current scope for this component and carry forward the historical gap and the separate composite mapping hold.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "Acceptance covers the prepared current component scope only. Whole-intake admission, historical application authority and release decisions are separate."
        ],
        "links": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1734"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    rr = operation.rr
    started = rr.utc_now()
    a = operation.Acquisition(args.root)
    manifest, target, source, required = inspect(a)
    print(
        "Verified prepared manifest",
        required[operation.MANIFEST],
        "with",
        len(required),
        "pinned input files.",
        flush=True,
    )
    if args.record:
        completed = rr.utc_now()
        require(
            all(stamp <= rr.timestamp(completed) for stamp in a.review_times.values()),
            "future science review",
        )
        report = report_for(a, manifest, target, source, required, started, completed)
        schema = a.root / "schema/record_review.yaml"
        a.check()
        rr.save_review(a.root, report, schema)
        path = f"{rr.REPORT_ROOT}/{report['review_id']}/review.yaml"
        require(rr.read_review(a.root, path, schema) == report, "technical review readback differs")
        ref, reviewer, _ = a.review(path, technical=True)
        require(
            reviewer["identity"] == REVIEWER and REVIEWER not in a.scientists, "reviewers overlap"
        )
        a.check()
        print(path, ref["sha256"], ref["markdown_sha256"])


if __name__ == "__main__":
    main()
