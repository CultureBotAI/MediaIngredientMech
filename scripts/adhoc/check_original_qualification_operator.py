"""Inspect an authentic four-owner qualification operator on M1 for MIM #1902, 2026-12-09.

Emit code and runtime commitments only. An operator canary has no prepared source or acceptance vote.
"""

import argparse
import json
from pathlib import Path

from mediaingredientmech.curate import qualified_correction
from mediaingredientmech.curate import qualified_correction_producer as replay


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
        inputs = replay.recorded_operator_inputs(publisher, reference)
        extra_paths = set(inputs.files) - set(reference["captured_original_files"])
        old, check = replay.recorded_qualification(publisher, reference, inputs)
        old_source = old["publication"]._intake_implementation().source
        reopened = old["OriginalOperator"](
            old_source, old["publication"]._CAPTURE, old["executing_module"](old_source), reference
        )
        reopened.check()
        check()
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
    }
    subject.check()
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
