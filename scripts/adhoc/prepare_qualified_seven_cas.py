"""Prepare original CAS diagnostics for a completed four-owner correction (#1879, 2026-12-09).

Read the original December acquisition, historical claims, and the published M5
operator witness. Preflight reports evidence only. Bind reconstructs the selected
native correction and produces unsigned claims for new, independent scientific reviews.
"""

import argparse
import copy
import json
import sys
from pathlib import Path
from types import ModuleType

import prepare_seven_current_cas_diagnostics as seven

five = seven.five
OPERATOR_RECORD = "reports/successor_sssom_20261208/qualified-operator-1871/m5-operator.json"
OPERATOR_RECORD_SHA = "dbf7c77c081ef79c7f5a5601ab2c521a59ea0e532aa40dfb48587614e1621ac4"
REPAIRED_OPERATOR_RECORD_SHA = "15891835ed20173cc22be564f6c0c1c02786e2ec28d57d2a7aa45de9014366ab"
COMPOSED_OPERATOR_RECORD_SHA = "f9b400e184773bb51430670df45a08e7279ccbf6849d0fd14c49acd44012a577"
LOADER = "src/mediaingredientmech/curate/qualified_publication_producer.py"
CLAIMS = "reports/successor_sssom_20261208/qualified-four-owner-seven-cas-claims.json"


def operator(root, witness):
    raw = witness.read_bytes()
    witness_sha = five.sha(raw)
    five.expect(
        witness_sha
        in {OPERATOR_RECORD_SHA, REPAIRED_OPERATOR_RECORD_SHA, COMPOSED_OPERATOR_RECORD_SHA},
        "unrecognized qualified operator witness",
    )
    expected = json.loads(raw)
    head = five.git(root, "rev-parse", "HEAD").decode().strip()
    five.git(root, "merge-base", "--is-ancestor", expected["operator_revision"], head)
    # Authenticate the programs before loading. The native capture also verifies the
    # bytes it actually executed, the complete roster, the environment and Git context.
    for name, pin in expected["publication_files"].items():
        content = (root / name).read_bytes()
        five.expect(
            content == five.git(root, "show", f"{head}:{name}") and five.sha(content) == pin,
            "changed qualified operator dependency: " + name,
        )
    content = (root / LOADER).read_bytes()
    five.expect(
        five.sha(content) == expected["publication_files"][LOADER], "qualified loader changed"
    )
    loader = ModuleType("_original_qualified_cas_publisher")
    loader.__file__ = str(root / LOADER)
    sys.path.insert(0, str(root / "src"))
    exec(compile(content, loader.__file__, "exec", dont_inherit=True), loader.__dict__)
    capture, publication = loader.load(root, content)
    native = capture.receipt(publication.native().Inputs(root))
    five.expect(
        native["files"] == expected["publication_files"]
        and native["runtime"] == expected["runtime"]
        and native["selected_context"]["state"] == "git_commit"
        and native["selected_context"]["git_revision"] == head
        and not native["selected_context"]["changed_inputs"],
        "qualified execution differs from the enrolled M5 operator",
    )
    capture.check_context(root, head)
    return capture, publication, head, witness_sha


def preflight(claims, operator_head, witness_sha):
    """Report exactly which original inputs passed review before an endpoint is selected."""
    from kg_microbe_utils import stable_mim as claw

    return {
        "scope": "original CAS rows and current qualified operator before source binding",
        "acquisition": five.REVISION,
        "row_verifier_claw": five.CLAW,
        "historical_claims_sha256": seven.OLD_SHA,
        "canonical": claims["canonical"],
        "final_mapping_review_sha256": seven.FINAL_SHA,
        "operator_revision": operator_head,
        "operator_witness_sha256": witness_sha,
        "diagnostics": [
            {
                "position": item["row_position"],
                "owner": item["owner"],
                "row_sha256": claw._cas_digest(item["row"]),
                "action": item["action"],
                "invalid_tokens": item["invalid_tokens"],
            }
            for item in claims["entries"]
        ],
        "bound_claims_written": False,
        "scientific_approval_added": False,
    }


def bind(claims, capture, publication, operator_head, root, head, ref, *, write=False):
    """Join all seven anchored selections to the original native four-owner endpoint."""
    api = publication.native()
    api.require(
        [e["row_position"] for e in claims["entries"]] == seven.POSITIONS, "all seven rows required"
    )
    root = api.root_path(root, "corrected generation target")
    api.require(
        api.git(root, "rev-parse", "HEAD").decode().strip() == head, "wrong corrected target HEAD"
    )
    api.git(root, "merge-base", "--is-ancestor", five.REVISION, head)
    inputs = api.Inputs(root)
    for name, pin in {
        claims["canonical"]["path"]: claims["canonical"]["sha256"],
        **claims["evidence_inputs"],
    }.items():
        api.require(
            inputs.read(name, pin) == api.git(root, "show", f"{head}:{name}"),
            "original CAS evidence differs in corrected target: " + name,
        )
    seven.check_claim_rows(publication, inputs, claims)
    endpoint = publication._successor(root, ref, inputs, generation=True)
    claims = copy.deepcopy(claims)
    claims["author"] = (
        "December MIM diagnostic review selection for the qualified four-owner source"
    )
    claims["head"] = head
    claims["source_correction"] = ref
    for field in ("manifest", "receipt"):
        reference = endpoint.reference[field]
        name, pin = reference["path"], reference["sha256"]
        inputs.read(name, pin)
        api.require(
            name not in claims["evidence_inputs"],
            "corrected source evidence overlaps an original path",
        )
        claims["evidence_inputs"][name] = pin
        for item in claims["entries"]:
            item["evidence"].append(name)
    publication._cas_source_correction({"cas_dispositions": {"content": claims}}, endpoint, ref)

    def terminal():
        endpoint.check()
        inputs.verify()
        capture.check_context(capture.root, operator_head)
        api.require(
            api.git(root, "rev-parse", "HEAD").decode().strip() == head, "corrected HEAD changed"
        )

    if write:
        writer = capture.script("src/mediaingredientmech/curate/immutable_source_evidence.py")
        review_files = capture.script("scripts/record_review.py")
        writer.store(
            root,
            Path(CLAIMS).parent.as_posix(),
            CLAIMS,
            five.json_bytes(claims),
            terminal,
            review_files,
        )
    else:
        terminal()
    return claims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--operator", required=True, type=Path)
    parser.add_argument(
        "--operator-witness",
        type=Path,
        help="pinned M5 operator record (defaults to the original #1874 selection)",
    )
    for name in ("acquisition", "claw", "historical"):
        parser.add_argument("--" + name, required=True, type=Path)
    commands = parser.add_subparsers(dest="mode", required=True)
    check = commands.add_parser(
        "preflight", help="check one or all original rows without writing claims"
    )
    check.add_argument("--position", type=int, choices=seven.POSITIONS)
    active = commands.add_parser(
        "bind", help="prepare unsigned claims against an actual completed corrected source"
    )
    active.add_argument("--target", required=True, type=Path)
    active.add_argument("--target-head", required=True)
    active.add_argument(
        "--endpoint", required=True, help="source-relative correction endpoint reference file"
    )
    active.add_argument("--endpoint-sha256", required=True)
    active.add_argument(
        "--write", action="store_true", help="install the verified claims at their versioned path"
    )
    args = parser.parse_args()
    operator_root = args.operator.resolve(strict=True)
    capture, pub, revision, witness_sha = operator(
        operator_root, args.operator_witness or operator_root / OPERATOR_RECORD
    )
    positions = [args.position] if args.mode == "preflight" and args.position else seven.POSITIONS
    acquisition = args.acquisition.resolve(strict=True)
    claims = seven.select(
        acquisition,
        args.claw.resolve(strict=True),
        args.historical,
        positions,
    )
    if args.mode == "preflight":
        inputs = pub.native().Inputs(acquisition)
        seven.check_claim_rows(pub, inputs, claims)
        inputs.verify()
        capture.check_context(operator_root, revision)
        print(json.dumps(preflight(claims, revision, witness_sha), ensure_ascii=False, indent=2))
        return
    target = args.target.resolve(strict=True)
    ref = {"path": args.endpoint, "sha256": args.endpoint_sha256}
    claims = bind(claims, capture, pub, revision, target, args.target_head, ref, write=args.write)
    raw = five.json_bytes(claims)
    print(
        json.dumps(
            {
                "scope": "unsigned qualified-source diagnostic selection",
                "written": args.write,
                "operator_revision": revision,
                "operator_witness_sha256": witness_sha,
                "claims": {"path": CLAIMS, "sha256": five.sha(raw)},
                "source_correction": ref,
                "scientific_approval_added": False,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
