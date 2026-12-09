"""Replay one original Ardacin owner and authenticated review inputs (#1955, 2026-12-09).

Inputs: immutable MIM history, frozen native TSV and the two reviewers' retained
acquisitions. Output: a material-only receipt and an ignored local input packet.
This projection does not qualify a full source or authorize publication.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import yaml

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import stable_sssom_publication as historical
from scripts import record_review

ROOT = Path(__file__).resolve().parents[2]
WORKTREES = ROOT.parent
BASE = "45ccdc360cf706bcd5a0e2cd29974b2d3159a556"
OWNER = "data/ingredients/mapped/Ardacin_B.yaml"
OWNER_REV = "783620bbf7b891aca8e849891b40f255c98f6e98"
PROPOSAL = "reports/ardacin_registry_identity_20261209/mapping-review-proposal.json"
PROPOSAL_REV = "2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d"
REVIEWS = {
    "primary": (
        "9fa6a31fe00a21543d1588804fb2d541db0c9ecb",
        "20261209T223538Z-ardacin-mapping-review-primary-owner",
        "mim-ardacin-mapping-primary-1954",
    ),
    "skeptic": (
        "9923f0f845945ebebbec176af551844172cc0839",
        "20261209T222942Z-ardacin-mapping-review-skeptic",
        "mim-ardacin-registry-skeptic-20261209",
    ),
}
NATIVE_SHA = "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"
OLD_SHA = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
HELD_SHA = "7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2).encode() + b"\n"


def blob(revision, path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(ROOT), "show", f"{revision}:{path}"]
    )


def require(value, message):
    if not value:
        raise ValueError(message)


def acquire():
    inputs = {primary.SCHEMA: blob(BASE, primary.SCHEMA)}
    pins, origins = {}, {}
    for role, (revision, folder, worktree) in REVIEWS.items():
        path = f"reviews/structured/{folder}/review.yaml"
        md = path.removesuffix(".yaml") + ".md"
        raw, markdown = blob(revision, path), blob(revision, md)
        report = record_review.parse_review_bundle(path, raw, markdown)
        require(
            record_review.source_provenance(ROOT, report)["status"]
            not in {"invalid", "unverified"},
            "Original review provenance cannot be reopened",
        )
        pins[role] = {"path": path, "sha256": sha(raw), "markdown_sha256": sha(markdown)}
        for name, content in ((path, raw), (md, markdown)):
            inputs[name] = content
            origins[name] = {"commit": revision, "path": name, "sha256": sha(content)}
        for ref in report["source"]["inputs"]:
            name = ref["path"]
            content = (
                (WORKTREES / worktree / name).read_bytes()
                if name.startswith(".temp/")
                else blob(revision, name)
            )
            require(sha(content) == ref["sha256"], f"Review input changed: {role}: {name}")
            require(name not in inputs or inputs[name] == content, f"Conflicting inputs: {name}")
            inputs[name] = content
            origins[name] = {
                "commit": None if name.startswith(".temp/") else revision,
                "path": name,
                "sha256": sha(content),
            }
    proposal = json.loads(inputs[PROPOSAL])
    item = {
        "subject_id": proposal["proposed_row"]["subject_id"],
        "generated_row_sha256": proposal["historical_replacement_sha256"],
        "owner": {"path": OWNER, "sha256": sha(inputs[OWNER])},
        "proposal": {"path": PROPOSAL, "sha256": sha(inputs[PROPOSAL])},
        **pins,
    }
    return inputs, origins, item


class Originals(dict):
    def read(self, name, expected=None):
        raw = self[name]
        require(expected is None or sha(raw) == expected, f"Changed captured input: {name}")
        return raw


def original_selection(inputs, products, op=historical):
    candidate = (products / "native-three-original/candidate.sssom.tsv").read_bytes()
    old = blob(OWNER_REV, op.CANONICAL)
    held = (products / "mim-reviewed-successor-783620bbf/withheld_mappings.sssom.tsv").read_bytes()
    require(
        (sha(candidate), sha(old), sha(held)) == (NATIVE_SHA, OLD_SHA, HELD_SHA),
        "Original TSV changed",
    )
    _, fields, old_rows = op.read_sssom(Path("old"), content=old)
    _, candidate_fields, new_rows = op.read_sssom(Path("candidate"), content=candidate)
    _, held_fields, held_rows = op.read_sssom(Path("withheld"), content=held)
    require(
        fields == candidate_fields == held_fields and len(fields) == 13, "Original columns differ"
    )
    subject = "MIM:0000376"
    old_view = [(i, r) for i, r in enumerate(old_rows, 1) if r["subject_id"] == subject]
    new_view = [(i, r) for i, r in enumerate(new_rows, 1) if r["subject_id"] == subject]
    require([i for i, _ in old_view] == [428, 429], "Original canonical positions differ")
    require([i for i, _ in new_view] == [447, 448], "Original native positions differ")
    require(
        [r for _, r in old_view] == [r for r in held_rows if r["subject_id"] == subject],
        "Original held rows differ",
    )
    owner = inputs[OWNER]
    require(owner == blob(OWNER_REV, OWNER), "Frozen owner differs")
    context = Originals(
        {
            name: blob(OWNER_REV, name)
            for name in (str(op.REGISTRY_PATH), str(op.LIFECYCLE_PATH), op.CONTRACT)
        }
    )
    empty_sidecar = op._tsv(op.SIDECAR_FIELDS, [])
    loaded = SimpleNamespace(
        inputs=context,
        records={OWNER: yaml.safe_load(owner)},
        owners={OWNER: SimpleNamespace(content=owner)},
        before={
            op.CANONICAL: SimpleNamespace(
                content=op._render_candidate(old, fields, [r for _, r in old_view])
            ),
            op.SUPPRESSIONS: SimpleNamespace(content=empty_sidecar),
        },
        candidate=op._render_candidate(candidate, fields, [r for _, r in new_view]),
        sidecar=empty_sidecar,
        manifest={},
        generation={"adoption": None},
        request={"generation": {"sha256": NATIVE_SHA}, "historical_reviews": []},
        history=[],
        successor=None,
    )
    selection = op._selection(loaded)
    entry = next(e for e in selection["rows"] if e["candidate_position"] == 2)
    loaded.request["generated_comments"] = {
        entry["entry_id"]: {
            "input_sha256": op.comment_input_sha256(entry),
            "reason": "Reproduce the original scoped November-comment selection; preserve held December row.",
        }
    }
    selected = op._selection(loaded)
    entry = next(e for e in selected["rows"] if e["candidate_position"] == 2)
    require(
        op.native().digest(entry["proposed_row"])
        == "78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37",
        "Historical selector differs",
    )
    return selected, {
        "canonical": {"sha256": OLD_SHA, "positions": [428, 429]},
        "native": {"sha256": NATIVE_SHA, "positions": [447, 448]},
        "withheld": {"sha256": HELD_SHA, "dispositions": ["WITHHOLD", "WITHHOLD"]},
        "scoped_positions": "Native selector positions 1/2 correspond to global native 447/448 and canonical 428/429; removed parent remains separate.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--products", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--packet", type=Path, default=ROOT / ".temp/registry-publication-1955/inputs"
    )
    parser.add_argument("--admit", action="store_true")
    parser.add_argument("--kg", type=Path)
    parser.add_argument("--baseline", type=Path)
    args = parser.parse_args()
    inputs, origins, item = acquire()
    selection, positions = original_selection(inputs, args.products)
    index = encoded({"schema_version": 1, "entries": [item]})
    try:
        primary.load_reviewed(index, inputs, parse_review_bundle=record_review.parse_review_bundle)
    except ValueError as exc:
        refusal = str(exc)
        require(
            "reviewed row or primary owner differs" in refusal,
            "Unexpected primary admission failure",
        )
    else:
        raise ValueError("Primary admission unexpectedly accepted the registry sibling")
    for name, raw in inputs.items():
        path = args.packet / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.exists():
            require(path.read_bytes() == raw, f"Refuse to overwrite different acquisition: {name}")
        else:
            path.write_bytes(raw)
        require(path.read_bytes() == raw, f"Persisted packet differs: {name}")
    result = {
        "scope": "one original material, authentic scientific pair, scoped native selector; no full-source qualification",
        "input_origins": origins,
        "input_sha256": {p: sha(v) for p, v in inputs.items()},
        "primary_index_probe": json.loads(index),
        "primary_admission_refusal": refusal,
        "originals": positions,
        "native_selection": selection,
        "new_row_sha256": json.loads(inputs[PROPOSAL])["proposed_row_sha256"],
        "release_decisions_added": 0,
        "source_qualification_verified": False,
    }
    if args.admit:
        require(
            args.baseline is not None and args.kg is not None,
            "Reopen the persisted canary and actual KG history first",
        )
        baseline_raw = args.baseline.read_bytes()
        baseline = json.loads(baseline_raw)
        require(baseline == result, "Persisted baseline canary differs")
        from mediaingredientmech.curate import registry_publication, registry_rows

        declaration = ".temp/ardacin-mapping-primary/kg-declaration.tsv"
        imported = ".temp/ardacin-mapping-primary/original-mim-owner.yaml"
        kg_original = subprocess.check_output(
            [
                "git",
                "--no-replace-objects",
                "-C",
                str(args.kg),
                "show",
                "78a0234605a5315fb2926ec4fdc61b3cda0345e0:kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv",
            ]
        )
        require(kg_original == inputs[declaration], "Original KG declaration differs")
        require(
            blob("64765dc94ef1e18cbae8042ea9209c5678b2b1c4", OWNER) == inputs[imported],
            "Original MIM import differs",
        )
        proposal = json.loads(inputs[PROPOSAL])
        entry = next(e for e in selection["rows"] if e["candidate_position"] == 2)
        urls = proposal["proposed_row"]["source"].split("|")
        admission = {
            **item,
            "entry_id": entry["entry_id"],
            "input_sha256": registry_rows.digest(entry),
            "historical_row_sha256": proposal["historical_held_registry_sha256"],
            "declaration": {
                "path": declaration,
                "sha256": sha(inputs[declaration]),
                "source_url": urls[0],
            },
            "import": {"path": imported, "sha256": sha(inputs[imported]), "source_url": urls[1]},
        }
        capture, publisher = registry_publication.implementation()
        index_raw = encoded({"schema_version": 1, "entries": [admission]})
        scoped = SimpleNamespace(
            root=ROOT,
            inputs=Originals({**inputs, registry_rows.INDEX: index_raw}),
            request={"review_inputs": {registry_rows.INDEX: sha(index_raw)}},
        )
        revised = publisher._registry_admission(scoped, selection)
        pins = scoped.registry_inputs
        after = next(e for e in revised["rows"] if e["entry_id"] == entry["entry_id"])
        require(after["proposed_row"] == proposal["proposed_row"], "Admitted row differs")
        require(
            after["registry_row_admission"]["prior_selection"] == entry, "Historical selection lost"
        )
        require(
            [e for e in revised["rows"] if e["entry_id"] != entry["entry_id"]]
            == [e for e in selection["rows"] if e["entry_id"] != entry["entry_id"]],
            "Separate parent changed",
        )
        try:
            publisher._selection(SimpleNamespace(successor=None))
        except ValueError as exc:
            missing_source = str(exc)
            require(
                "completed qualified correction required" in missing_source,
                "Unexpected source refusal",
            )
        else:
            raise ValueError("Unqualified source accepted")
        capture.verify()
        result.update(
            baseline_sha256=sha(baseline_raw),
            registry_admission=admission,
            admitted_selection=revised,
            admission_input_sha256=pins,
            publication_source_refusal=missing_source,
            publication_producer_files={p: sha(v[0]) for p, v in capture.files.items()},
            native_prepare_code_preserved=publisher.prepare.__code__.co_code
            == historical.prepare.__code__.co_code,
            native_verify_code_preserved=publisher.verify_completed.__code__.co_code
            == historical.verify_completed.__code__.co_code,
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(encoded(result))
    require(json.loads(args.output.read_bytes()) == result, "Persisted canary differs")
    print(
        json.dumps(
            {
                "output": str(args.output),
                "sha256": sha(args.output.read_bytes()),
                "inputs": len(inputs),
                "primary_admission": "REFUSED",
                "release_decisions_added": 0,
            }
        )
    )


if __name__ == "__main__":
    main()
