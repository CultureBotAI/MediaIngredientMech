"""Check the ordinary Claw diagnostic generation using MIM's independent replay.

2026-12-09, MIM #1856. Inputs are the diagnostic manifest and its physical MIM,
Claw and KG-Microbe roots. Print the digests of the three byte-reproduced outputs.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path

from mediaingredientmech.curate import stable_sssom_publication as publication


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def replay(root, claw, kg, manifest_path, *, publisher=publication, expected_manifest_sha256=None):
    manifest_raw = manifest_path.read_bytes()
    if expected_manifest_sha256 is not None and digest(manifest_raw) != expected_manifest_sha256:
        raise ValueError("Diagnostic manifest differs from the selected generation")
    manifest = json.loads(manifest_raw)
    roots = (root, claw, kg)
    captured, absent = {}, []
    for item in manifest["source_inputs"]:
        path = Path(item["path"])
        if not path.is_absolute() or not any(path.is_relative_to(parent) for parent in roots):
            raise ValueError(f"Diagnostic input outside selected roots: {path}")
        if item["sha256"] is None:
            if os.path.lexists(path):
                raise ValueError(f"Diagnostic input appeared: {path}")
            absent.append(path)
        else:
            frozen = publisher.FrozenFile.capture(path)
            if digest(frozen.content) != item["sha256"]:
                raise ValueError(f"Diagnostic input changed: {path}")
            captured[str(path)] = frozen
    if len(captured) + len(set(absent)) != len(manifest["source_inputs"]):
        raise ValueError("Duplicate diagnostic source input")
    outputs, contents = {}, {}
    for artifact in manifest["artifacts"]:
        name = {"sssom": "sssom", "suppressed_aliases": "suppressions"}[artifact["role"]]
        path = Path(artifact["path"])
        if not path.is_absolute() or path.parent != manifest_path.parent:
            raise ValueError(f"Expected sibling diagnostic output: {path}")
        raw = path.read_bytes()
        if digest(raw) != artifact["sha256"] or name in outputs:
            raise ValueError(f"Duplicate or changed diagnostic output: {path}")
        outputs[name] = {"path": str(path)}
        contents[name] = raw
    receipt = {"outputs": outputs}
    for name in ("registry_retirement_proposal", "cas_dispositions"):
        if (reference := manifest.get(name)) is not None:
            receipt[name] = {
                "path": str(Path(reference["path"]).relative_to(root)),
                "sha256": reference["sha256"],
            }
    publisher._check_primary_method_index(
        root, manifest["source_revisions"]["mim"], claw, captured, historical=True
    )
    publisher._replay_generation(
        root,
        claw,
        kg,
        receipt,
        manifest,
        manifest_raw,
        contents["sssom"],
        contents["suppressions"],
        captured,
        absent,
    )
    return {
        "scope": "diagnostic generation byte comparison",
        "source_revisions": manifest["source_revisions"],
        "registered_owners_in_generation": len(manifest["owner_subjects"]),
        "enrolled_method_owners": sorted(manifest["reviewed_primary_methods"]),
        "rows": manifest["emitted_rows"],
        "sha256": {
            name: digest(raw) for name, raw in {**contents, "manifest": manifest_raw}.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mim", "claw", "kg", "manifest"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = replay(
        args.mim.resolve(), args.claw.resolve(), args.kg.resolve(), args.manifest.resolve()
    )
    print(json.dumps(result, sort_keys=True, indent=2))
