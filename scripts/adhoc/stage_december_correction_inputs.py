"""Stage original M5 evidence in a separate December correction checkout (#1786, 2026-12-09).

Inputs are a pinned Git target, the original four-owner request and its evidence mirror.
Print a verified inventory receipt. This command only writes the request's evidence directory.
"""

import argparse
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from mediaingredientmech.curate import expanded_source_qualification as profile
from mediaingredientmech.curate import qualified_correction, qualified_publication
from mediaingredientmech.curate import stable_id_adoption as api
from mediaingredientmech.validation.intake_source_transition import inventory_digest

OPERATOR = "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
VALIDATOR_OPERATOR = "18177bf08a69784be9f5f575c5c91da8c5968d8b"
VALIDATOR_HISTORY = "8393b4a9d0de448f2e2a6160910322efce83e7645c70b3a428f1b863b778d3d2"
VALIDATOR_CAPTURE = "828f94c0c37a6cd35ac945c47d6e0adf2a3b8636e8419af7f14e554a37ab6400"
INTAKE_COMMIT = "ad08d69ef4090d625433c47d57c7be87da5677f4"
APPLICATION = "reports/native_expanded_intake_20261209/application.json"
APPLICATION_SHA = "8b7dcbfc989614fba8193dfe583325f343bee16fd0e24a2de5327096e62a9435"


def stage_evidence(target, mirror, references):
    pins = {}
    for ref in references:
        name, pin = ref["path"], ref["sha256"]
        api.relative(name)
        api.require(pins.setdefault(name, pin) == pin, "conflicting evidence pins")
    (parent,) = {Path(name).parent for name in pins}
    api.require(parent.parent == Path(".temp"), "unexpected evidence directory")
    original = api.Inputs(mirror)
    final = target / parent
    api.no_alias(final)
    for name, pin in pins.items():
        original.read(name, pin)
    final.parent.mkdir(exist_ok=True)
    if not final.exists():
        with TemporaryDirectory(dir=final.parent) as temporary:
            stage = Path(temporary) / "inputs"
            stage.mkdir()
            for name, frozen in original.files.items():
                (stage / Path(name).name).write_bytes(frozen.content)
            try:
                stage.rename(final)
            except OSError:
                if not final.is_dir():
                    raise
    installed = api.Inputs(target)
    for name, pin in pins.items():
        installed.read(name, pin)
    original.verify()

    def verify_installed():
        installed.verify()
        api.no_alias(final)
        actual = {path.relative_to(target).as_posix() for path in final.iterdir()}
        api.require(actual == set(pins), "target evidence directory differs from selected files")
        return pins

    return verify_installed


def input_operator(target, executing, prospective_validator):
    """Select the fixed revision for staging or checking the original review inputs."""
    if not prospective_validator:
        return OPERATOR
    for root in (target, executing):
        api.require(
            api.git(root, "rev-parse", "--is-shallow-repository").strip() == b"false"
            and api.sha(api.git(root, "--no-replace-objects", "rev-list", "HEAD"))
            == VALIDATOR_HISTORY,
            "prospective validator needs its complete Git history in both checkouts",
        )
    return VALIDATOR_OPERATOR


def check_validator_capture(source, release):
    """Rebuild the portable #2081 inspect output from the actual native captures."""
    witness = {
        "scope": "committed correction and publication operators",
        "operator_revision": VALIDATOR_OPERATOR,
        "source_files": source["files"],
        "publication_files": release["files"],
        "runtime": release["runtime"],
    }
    raw = (json.dumps(witness, sort_keys=True, indent=2) + "\n").encode()
    api.require(
        source["runtime"] == release["runtime"] and api.sha(raw) == VALIDATOR_CAPTURE,
        "prospective correction/publication files or runtime differ from the reviewed capture",
    )


def program_check(target, capture, publisher, operator):
    receipts = []
    program_inputs = api.Inputs(target)
    for program in (capture, publisher):
        api.require(program.start_context(program.root) == operator, "different executing operator")
        native = program.receipt(program_inputs)
        context = native["selected_context"]
        api.require(
            context["state"] == "git_commit"
            and context["git_revision"] == operator
            and not context["changed_inputs"],
            "selected program files differ from their commit",
        )
        receipts.append(native)
    if operator == VALIDATOR_OPERATOR:
        check_validator_capture(*receipts)

    def recheck():
        program_inputs.verify()
        if operator == VALIDATOR_OPERATOR:
            input_operator(target, capture.root, True)
            for program in (capture, publisher):
                program.check_context(program.root, operator)

    return recheck


def run(target, archive, mirror, canary, *, prospective_validator=False):
    for root in (target, archive, mirror):
        api.no_alias(root)
        api.require(root.is_absolute() and root == root.resolve(), "use canonical absolute roots")
    capture, correction = qualified_correction.implementation()
    publisher, _ = qualified_publication.implementation()
    for source in (archive, mirror, capture.root):
        correction._disjoint(target, source)
    operator = input_operator(target, capture.root, prospective_validator)
    identity = correction._identity(target)
    api.require(identity["head"] == operator, "target must select the prospective operator")
    verify_programs = program_check(target, capture, publisher, operator)

    files = api.Inputs(target)
    proof = api.document(files.read(profile.PROOF, profile.PROOF_SHA))
    raw = api.git(target, "show", INTAKE_COMMIT + ":" + APPLICATION)
    api.require(api.sha(raw) == APPLICATION_SHA, "source application differs")
    application = api.document(raw)
    api.require(target != Path(application["root"]), "target is the original M5 acquisition")
    if Path(application["root"]).is_dir():
        correction._disjoint(target, Path(application["root"]))
    manifest = application["manifest"]
    api.require(
        application["state"] == "COMPLETE" and manifest["sha256"] == profile.EXPANSION_MANIFEST_SHA,
        "source application or preparation differs",
    )
    prepared = files.ref(manifest)
    states = proof["current_source_sha256"]
    api.require(
        prepared["source_sha256"] == states
        and prepared["owner_inventory_sha256"] == proof["current_owner_inventory_sha256"]
        and prepared["source_acquisition"]["head"] == proof["current_revision"],
        "expansion and four-owner proof disagree",
    )
    for name, pin in states.items():
        if pin is None:
            api.no_alias(target / name)
            api.require(
                not os.path.lexists(target / name), "unexpected publication artifact: " + name
            )
        else:
            files.read(name, pin)
    selected = proof["owners"]
    ledger = api.document(files.read(profile.DECISIONS, profile.DECISIONS_SHA))
    profile.current_holds(files.read("mappings/ingredient_mappings.sssom.tsv"), ledger, selected)
    historical = api.Inputs(archive)
    request = historical.ref(profile.ORIGINAL_REQUEST)
    before = {row["path"]: row["before_sha256"] for row in selected.values()}
    operations = profile.four_operations(request["operations"], selected, before)
    if canary:
        ids = profile.OWNERS[:1]
        name = selected[ids[0]]["path"]
        inventory = {name: api.sha(files.read(name, before[name]))}
    else:
        ids = profile.OWNERS
        inventory = api.hashes(api.inventory(target))
        api.require(
            len(inventory) == prepared["native_owners"]
            and inventory_digest(inventory) == prepared["owner_inventory_sha256"],
            "complete target owner inventory differs from the M5 intake",
        )
        profile.four_operations(request["operations"], selected, inventory)

    refs = [request["source_context"], request["operational_policy"]]
    for mid in ids:
        op = operations[mid]
        api.require(op["proposal"] == selected[mid]["proposal"], "proposal path or hash differs")
        refs.extend([op["proposal"], *op["evidence"]])
    verify_installed = stage_evidence(target, mirror, refs)
    historical.verify()
    files.verify()
    for name, pin in states.items():
        if pin is None:
            api.no_alias(target / name)
            api.require(not os.path.lexists(target / name), "publication state changed: " + name)
    if not canary:
        api.require(
            api.hashes(api.inventory(target)) == inventory, "target owner inventory changed"
        )
    api.require(identity == correction._identity(target), "target Git identity changed")
    pins = verify_installed()
    verify_programs()
    return {
        "scope": "one-owner input canary" if canary else "complete correction input staging",
        "target": identity,
        "source_application_sha256": APPLICATION_SHA,
        "owner_count_checked": len(inventory),
        "owner_inventory_sha256": inventory_digest(inventory),
        "selected_owners": list(ids),
        "source_states": states,
        "evidence_files": len(pins),
        "evidence_inventory_sha256": inventory_digest(pins),
        "source_program_files": len(capture.files),
        "publication_program_files": len(publisher.files),
        "source_qualification_granted": False,
        "scientific_assessments_created": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("target", "archive", "mirror"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--canary", action="store_true")
    parser.add_argument(
        "--prospective-validator",
        action="store_true",
        help="Stage inputs at the fixed 18177 validator revision.",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            run(
                args.target,
                args.archive,
                args.mirror,
                args.canary,
                prospective_validator=args.prospective_validator,
            ),
            sort_keys=True,
            indent=2,
        )
    )
