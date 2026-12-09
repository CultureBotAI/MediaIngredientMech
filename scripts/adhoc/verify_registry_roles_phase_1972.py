"""Verify immutable scoped admission and real-input refusals (#1972, 2026-12-09).

Inputs: a named code commit, the two persisted material canaries, exact captured
input packet. Output: append-only phase receipt and ordinary CLI refusal log.
This validates implementation evidence, not full-source or scientific approval.
"""

import argparse
import copy
import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import registry_roles as roles
from mediaingredientmech.curate import registry_roles_publication
from scripts.adhoc import replay_registry_roles_1972 as replay

ROOT = replay.ROOT


def output_path(value, root=ROOT):
    """Resolve the CLI destination before work and keep receipt locators portable."""
    path = value.resolve()
    replay.require(
        path.is_relative_to(root.resolve()), "Phase output must be inside this repository"
    )
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--packet", type=Path, default=ROOT / ".temp/registry-roles-1972/inputs")
    args = parser.parse_args()
    args.output = output_path(args.output)
    commit = subprocess.check_output(
        ["git", "rev-parse", args.commit + "^{commit}"], cwd=ROOT, text=True
    ).strip()
    capture, publisher = registry_roles_publication.implementation()
    for name, (raw, _) in capture.files.items():
        replay.require(
            replay.blob(commit, name) == raw, "Captured code differs from immutable commit: " + name
        )
    helper = Path(__file__).resolve().relative_to(ROOT).as_posix()
    replay.require(
        replay.blob(commit, helper) == Path(__file__).read_bytes(),
        "Verification helper differs from immutable commit",
    )
    results = []
    for material in ("ardacin", "ristocetin"):
        path = ROOT / f"reports/registry_roles_publication_1972/{material}-canary.json"
        raw = path.read_bytes()
        replay.require(
            raw == replay.blob(commit, path.relative_to(ROOT).as_posix()),
            "Canary differs from immutable commit",
        )
        receipt = json.loads(raw)
        replay.verify_receipt(receipt, capture, args.packet)
        inputs = {name: (args.packet / name).read_bytes() for name in receipt["input_sha256"]}
        original = receipt["registry_admission"]
        selected = receipt["native_selection"]

        def admission(item, originals, selected=selected):
            index = replay.encoded({"schema_version": 2, "entries": [item]})
            loaded = SimpleNamespace(
                root=ROOT,
                inputs=replay.Originals({**originals, roles.INDEX: index}),
                request={"review_inputs": {roles.INDEX: replay.sha(index)}},
            )
            return publisher._registry_admission(loaded, selected)

        # Actual genuine paired assessment is read again from verified bytes.
        replay.require(
            admission(original, inputs) == receipt["admitted_selection"],
            "Native admission does not reproduce exact saved selection",
        )
        refusals = {}
        for mutation in (
            "wrong_role",
            "altered_declaration",
            "altered_import",
            "missing_skeptic",
            "rehashed_unreviewed_source",
            "wrong_native_selection",
        ):
            item, changed = copy.deepcopy(original), dict(inputs)
            if mutation == "wrong_role":
                item["registry_role"] = (
                    roles.PRIMARY if item["registry_role"] == roles.SIBLING else roles.SIBLING
                )
                expected = "role contradicts the frozen owner"
            elif mutation in {"altered_declaration", "altered_import"}:
                field = "declaration" if mutation == "altered_declaration" else "import"
                changed[item[field]["path"]] += b"\nchanged"
                expected = "Changed captured input"
            elif mutation == "missing_skeptic":
                del item["skeptic"]
                expected = "invalid registry entry"
            elif mutation == "rehashed_unreviewed_source":
                ref = item["proposal"]
                proposal = json.loads(changed[ref["path"]])
                proposal["proposed_row"]["source"] += "|unreviewed-source"
                proposal["proposed_row_sha256"] = primary._row_digest(proposal["proposed_row"])
                changed[ref["path"]] = replay.encoded(proposal)
                ref["sha256"] = replay.sha(changed[ref["path"]])
                expected = (
                    "reviewed source must name exactly"
                    if material == "ardacin"
                    else "Changed captured input"
                )
            else:
                item["input_sha256"] = "0" * 64
                expected = "complete native selection preimage differs"
            try:
                admission(item, changed)
            except ValueError as exc:
                refusals[mutation] = str(exc)
                replay.require(
                    expected in str(exc), "Unexpected negative-control refusal: " + str(exc)
                )
            else:
                raise ValueError("Mutation accepted: " + mutation)
        results.append(
            {
                "material": material,
                "canary_path": path.relative_to(ROOT).as_posix(),
                "canary_sha256": replay.sha(raw),
                "actual_full_row_sha256": receipt["new_row_sha256"],
                "native_exact_reproduction": True,
                "verified_original_input_count": len(inputs),
                "refusals": refusals,
            }
        )
    # Invoke the normal public CLI. No source receipt is fabricated and no full
    # generation job starts. The required qualified-source pair is unavailable.
    stage = ROOT / ".temp/registry-roles-1972/refused-native-stage"
    replay.require(not stage.exists(), "Refusal stage unexpectedly exists before probe")
    command = [
        sys.executable,
        "-m",
        "mediaingredientmech.curate.registry_roles_publication",
        "generate",
        "--root",
        str(ROOT),
        "--stage",
        str(stage),
    ]
    proc = subprocess.run(
        command, cwd=ROOT, env={**os.environ, "PYTHONPATH": "src:."}, capture_output=True, text=True
    )
    replay.require(
        proc.returncode != 0 and "with both digests" in proc.stderr,
        "Ordinary CLI did not refuse incomplete qualified source",
    )
    replay.require(not stage.exists(), "Refused CLI created a generation stage")
    log = args.output.with_name(args.output.stem + "-native-refusal.log")
    replay.persist(log, (proc.stdout + proc.stderr).encode())
    capture.verify()
    result = {
        "scope": "Immutable implementation phase only; original scientific decisions remain unchanged.",
        "commit": commit,
        "verification_helper": {"path": helper, "sha256": replay.sha(Path(__file__).read_bytes())},
        "producer_files": {name: replay.sha(raw) for name, (raw, _) in capture.files.items()},
        "canaries": results,
        "ordinary_cli": {
            "command": command,
            "exit_code": proc.returncode,
            "log_path": str(log.relative_to(ROOT)),
            "log_sha256": replay.sha(log.read_bytes()),
            "stage_absent_after_refusal": True,
        },
        "source_qualification_verified": False,
        "release_dispositions_added": 0,
        "remaining_step": "Supply the actual completed qualified full source and current CAS dispositions, regenerate the full native selection, bind its exact entry preimages, and obtain separate complete publication assessments before prepare/apply/verify.",
    }
    replay.persist(args.output, replay.encoded(result))
    print(
        json.dumps(
            {
                "receipt": str(args.output),
                "sha256": replay.sha(args.output.read_bytes()),
                "commit": commit,
                "real_refusals": sum(len(result["refusals"]) for result in results),
            }
        )
    )


if __name__ == "__main__":
    main()
