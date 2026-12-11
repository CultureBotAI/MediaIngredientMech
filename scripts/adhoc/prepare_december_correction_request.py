"""Check proposed December record changes and compose an unsigned request (#1786, 2026-12-09).

Read the staged target, original archived request and, for draft mode, completed source
qualification. Emit JSON on stdout. The native correction inspector authenticates the
predecessor and produces the payloads for scientific review.
"""

import argparse
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

from stage_december_correction_inputs import (
    APPLICATION,
    APPLICATION_SHA,
    input_operator,
    program_check,
)

from mediaingredientmech.curate import expanded_source_qualification as profile
from mediaingredientmech.curate import qualified_correction, qualified_publication
from mediaingredientmech.curate import stable_id_adoption as api
from mediaingredientmech.validation.intake_source_transition import inventory_digest, load_record


def unsigned_operations(operations):
    return [dict(operation, primary=None, skeptic=None) for operation in operations]


def check_identifier_ownership(correction, records, replacements):
    index = correction.build_record_index(records)
    for mid, (name, identifier) in replacements.items():
        api.require(index.lookup(mid) == name, "permanent ID resolves to a different owner")
        api.require(
            all(
                path == name for path, row in records.items() if row.get("identifier") == identifier
            )
            and all(path == name for path in index.aliases.get(identifier, ())),
            "replacement identifier collides in the expanded source: " + mid,
        )


def check_proposals(correction, target, records, operations, selected, files, timestamp, registry):
    native = correction.native()
    projection = dict(records)
    changes = {}
    written_hashes = {}
    replacements = {}
    native_input = SimpleNamespace(root=target, request={"timestamp": timestamp})
    for mid in selected:
        op = operations[mid]
        name = op["before"]["path"]
        before = records[name]
        proposal = op["proposal"]
        after = native.load_yaml(files.read(proposal["path"], proposal["sha256"]))
        for ref in op["evidence"]:
            files.read(ref["path"], ref["sha256"])
        delta = correction._validate_change(native_input, op, before, after)
        api.require(op["after_path"] == name, "profile requires an in-place correction")
        projection[name] = after
        written_hashes[name] = native.sha(native.serialized(after, target / native.SCHEMA))
        changes[mid] = sorted(delta)
        if before.get("identifier") != after["identifier"]:
            replacements[mid] = (name, after["identifier"])
    correction.validate_records(registry, projection)
    for population in (records, projection):
        check_identifier_ownership(correction, population, replacements)
    return changes, written_hashes


def qualification(files, digest, correction, archive, proof, timestamp):
    source = files.root
    receipt_ref = {"path": profile.APPLICATION, "sha256": digest}
    receipt = files.ref(receipt_ref)
    api.require(
        receipt["state"] == "COMPLETE"
        and receipt["capability"] == profile.CAPABILITY
        and receipt["root"] == str(source)
        and receipt["authorized_action"] == profile.ACTION
        and receipt["manifest"]["path"] == profile.MANIFEST
        and receipt["release_approval"] is False
        and receipt["maintained_writes"] == []
        and receipt["source_binding_edges"] == 0,
        "select the completed four-owner source qualification",
    )
    manifest = files.ref(receipt["manifest"])
    acceptance = receipt["acceptance"]
    assessment = files.read(acceptance["path"], acceptance["sha256"])
    files.read(str(Path(acceptance["path"]).with_name("review.md")), acceptance["markdown_sha256"])
    api.require(
        datetime.fromisoformat(str(api.load_yaml(assessment)["finished_at"])) <= timestamp,
        "request predates source acceptance",
    )
    states = manifest["maintained_file_sha256"]
    api.require(
        manifest["state"] == "PREPARED"
        and manifest["capability"] == profile.CAPABILITY
        and manifest["source_identity"] == correction._identity(source)
        and manifest["historical_four_root"] == str(archive)
        and manifest["historical_four_request"] == profile.ORIGINAL_REQUEST
        and manifest["selected_owners"] == list(profile.OWNERS)
        and manifest["expanded_application"] == {"path": APPLICATION, "sha256": APPLICATION_SHA}
        and manifest["owner_inventory_sha256"] == proof["current_owner_inventory_sha256"]
        and states == proof["current_source_sha256"],
        "qualification does not select the original December source",
    )
    return {
        "kind": profile.CAPABILITY,
        "identity": manifest["source_identity"],
        "manifest": receipt["manifest"],
        "receipt": receipt_ref,
        "publication_beforeimages": {name: states[name] for name in correction.PUBLICATION},
        "historical_reviews": manifest["historical_native_predecessor"]["historical_reviews"],
    }


def run(args):
    prospective_validator = getattr(args, "prospective_validator", False)
    api.require(
        not prospective_validator or args.command == "check",
        "prospective validator selection is restricted to the input check",
    )
    capture, correction = qualified_correction.implementation()
    target = api.root_path(args.target, "staged correction target")
    archive = api.root_path(args.archive, "archived request")
    correction._disjoint(target, archive)
    correction._disjoint(target, capture.root)
    operator = input_operator(target, capture.root, prospective_validator)
    identity = correction._identity(target)
    api.require(
        identity["head"] == operator == capture.start_context(capture.root), "wrong operator"
    )
    if prospective_validator:
        publisher, _ = qualified_publication.implementation()
        verify_programs = program_check(target, capture, publisher, operator)
    files = api.Inputs(target)
    context = capture.receipt(files)["selected_context"]
    api.require(
        context["state"] == "git_commit" and not context["changed_inputs"],
        "selected program files differ from their commit",
    )
    proof = files.ref({"path": profile.PROOF, "sha256": profile.PROOF_SHA})
    original_files = api.Inputs(archive)
    original = original_files.ref(profile.ORIGINAL_REQUEST)
    draft = args.command == "draft"
    if draft:
        source = api.root_path(args.source, "original qualification source")
        correction._disjoint(target, source)
        api.require(bool(args.curator.strip()), "curator required")
        source_files = api.Inputs(source)
    timestamp = args.timestamp if draft else original["timestamp"]
    stamp = datetime.fromisoformat(timestamp)
    api.require(stamp.utcoffset() == timedelta(0), "UTC timestamp required")
    if draft:
        predecessor = qualification(
            source_files, args.qualification_sha256, correction, archive, proof, stamp
        )
    states = proof["current_source_sha256"]
    for name, pin in states.items():
        if pin is not None:
            files.read(name, pin)
        else:
            api.no_alias(target / name)
            api.require(
                not os.path.lexists(target / name), "unexpected publication artifact: " + name
            )
    for key in ("source_context", "operational_policy"):
        files.ref(original[key])
    frozen = api.inventory(target)
    inventory = api.hashes(frozen)
    digest = inventory_digest(inventory)
    api.require(digest == proof["current_owner_inventory_sha256"], "target inventory differs")
    registry = correction.parse_registry(*(files.read(name) for name in correction.LEDGERS))
    records = {name: load_record(owner.content) for name, owner in frozen.items()}
    correction.validate_records(registry, records)
    ops = profile.four_operations(original["operations"], proof["owners"], inventory)
    selected = profile.OWNERS[:1] if getattr(args, "canary", False) else profile.OWNERS
    for mid in selected:
        op = ops[mid]
        api.require(
            op["proposal"] == proof["owners"][mid]["proposal"], "different proposal reference"
        )
    changes, written_hashes = check_proposals(
        correction, target, records, ops, selected, files, timestamp, registry
    )
    api.require(
        api.hashes(api.inventory(target)) == inventory, "target owners changed during check"
    )
    for name, pin in states.items():
        if pin is None:
            api.no_alias(target / name)
            api.require(not os.path.lexists(target / name), "publication state changed: " + name)
    api.require(correction._identity(target) == identity, "target Git identity changed")
    capture.check_context(capture.root, operator)
    original_files.verify()
    files.verify()
    if prospective_validator:
        verify_programs()
    if not draft:
        return {
            "scope": "proposed record fit against the complete pre-correction registry",
            "owner_count": len(inventory),
            "owner_inventory_sha256": digest,
            "projected_inventory_sha256": inventory_digest(inventory | written_hashes),
            "serialized_owner_sha256": written_hashes,
            "original_request_sha256": profile.ORIGINAL_REQUEST["sha256"],
            "changed_fields": changes,
            "operator_revision": operator,
            "scientific_assessments_created": 0,
            "records_written": 0,
        }
    api.require(
        correction._identity(source) == predecessor["identity"], "source Git identity changed"
    )
    source_files.verify()
    return {
        "schema_version": 1,
        "capability": correction.CAPABILITY,
        "identity": identity,
        "predecessor": predecessor,
        "timestamp": timestamp,
        "curator": args.curator,
        "claw_root": original["claw_root"],
        "operational_policy": original["operational_policy"],
        "source_context": original["source_context"],
        "target_inventory": inventory,
        "target_inputs": {name: states[name] for name in (*api.AGGREGATES, *correction.LEDGERS)},
        "operations": unsigned_operations([ops[mid] for mid in selected]),
        "context": None,
        "payloads": None,
        "review_inputs": {},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check")
    check.add_argument("--canary", action="store_true")
    check.add_argument(
        "--prospective-validator",
        action="store_true",
        help="Check the staged inputs at the fixed 18177 validator revision.",
    )
    request = commands.add_parser("draft")
    request.add_argument("--source", type=Path, required=True)
    request.add_argument("--qualification-sha256", required=True)
    request.add_argument("--timestamp", required=True)
    request.add_argument("--curator", required=True)
    sys.stdout.buffer.write(api.encoded(run(parser.parse_args())))
