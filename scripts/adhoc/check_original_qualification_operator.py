"""Inspect an authentic four-owner qualification operator on M1 for MIM #1902, 2026-12-09.

Emit code and runtime commitments only. An operator canary has no prepared source or acceptance vote.
"""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from mediaingredientmech.curate import qualified_correction
from mediaingredientmech.curate import qualified_correction_producer as replay


def portable_control(checkout, reference, original):
    """Reopen physical copies with the same acquisition reader used for qualified semantic publication."""
    from mediaingredientmech import native_acquisition
    from mediaingredientmech.validation import current_semantic_release, semantic_transition

    readers = semantic_transition._QualifiedReaders(checkout)
    api = readers.steps.api
    with TemporaryDirectory() as temporary:
        directory = Path(temporary).resolve(strict=True)
        files = []
        for name, frozen in sorted(original.files.items()):
            member = "members/" + name
            physical = directory / member
            physical.parent.mkdir(parents=True, exist_ok=True)
            physical.write_bytes(frozen.content)
            files.append(
                {
                    "root": str(original.root),
                    "path": name,
                    "sha256": api.sha(frozen.content),
                    "member": member,
                    "acquired_from": str(frozen.path),
                }
            )
        raw = api.encoded(
            {
                "schema_version": 1,
                "capability": native_acquisition.CAPABILITY,
                "scope": "semantic_reconstruction_not_transaction_reexecution",
                "files": files,
                "publication": {},
                "sources": [],
                "history": {},
            }
        )
        packet = {"path": "operator-evidence.json", "sha256": api.sha(raw)}
        (directory / packet["path"]).write_bytes(raw)
        inputs = current_semantic_release.Inputs(directory)
        evidence = semantic_transition.Evidence(inputs, packet)
        checked = readers.steps.original_operator(checkout, evidence.read, reference)
        inputs.recheck()
        readers.check()
        expected = {entry["path"]: entry["sha256"] for entry in files}
        if checked.pins != expected:
            raise ValueError("portable operator did not require every physical acquired member")
        return {"members": len(expected), "file_map_sha256": api.digest(expected)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-native-reference", type=argparse.FileType("x"))
    parser.add_argument("--reopen", type=Path)
    args = parser.parse_args()
    corrected_capture, correction = qualified_correction.implementation()
    original = correction.qualification_main.__globals__
    publisher = original["publication"]
    intake = publisher._intake_implementation().source
    subject = original["OriginalOperator"](
        intake, publisher._CAPTURE, original["executing_module"](intake)
    )
    reference = subject.reference
    extra_paths = set(corrected_capture.files) - set(publisher._CAPTURE.files)
    current_differs = False
    portable = None
    if args.reopen:
        reference = intake.api.document(args.reopen.read_bytes())
        if reference != subject.reference:
            try:
                original["OriginalOperator"](
                    intake, publisher._CAPTURE, original["executing_module"](intake), reference
                )
            except ValueError as exc:
                if "current producer differs from original qualification" not in str(exc):
                    raise
                current_differs = True
        inputs = replay.recorded_operator_inputs(publisher, reference, SimpleNamespace(**original))
        extra_paths = set(inputs.files) - set(reference["captured_original_files"])
        old, check = replay.recorded_qualification(publisher, reference, inputs)
        old_source = old["publication"]._intake_implementation().source
        reopened = old["OriginalOperator"](
            old_source, old["publication"]._CAPTURE, old["executing_module"](old_source), reference
        )
        reopened.check()
        check()
        portable = {
            "historical": portable_control(corrected_capture.root, reference, inputs),
            "same_program": portable_control(
                corrected_capture.root, subject.reference, subject.inputs
            ),
        }
        publisher.require(
            reopened.reference == reference, "replayed historical operator reference differs"
        )
    if args.write_native_reference:
        with args.write_native_reference as stream:
            json.dump(reference, stream, sort_keys=True)
            stream.write("\n")
    result = {
        "scope": "qualification_operator_only",
        "original_operator_revision": reference["identity"]["head"],
        "qualification_module_sha256": reference["module_sha256"],
        "publisher_sha256": reference["captured_original_files"][
            "src/mediaingredientmech/curate/stable_sssom_publication.py"
        ],
        "publisher_files": len(reference["captured_original_files"]),
        "publisher_file_map_sha256": intake.api.digest(reference["captured_original_files"]),
        "extra_correction_paths": sorted(extra_paths),
        "runtime": reference["captured_original_runtime"],
        "source_qualification_verified": False,
        "prospective_operator_revision": subject.identity["head"] if args.reopen else None,
        "prospective_publisher_sha256": subject.reference["captured_original_files"][
            "src/mediaingredientmech/curate/stable_sssom_publication.py"
        ]
        if args.reopen
        else None,
        "original_strict_reconstruction_rejected_prospective_bytes": current_differs,
        "portable_code_readback": portable,
    }
    subject.check()
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
