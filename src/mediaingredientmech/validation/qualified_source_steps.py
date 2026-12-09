"""Read the scoped December interval between original and four-owner semantic source steps."""

from pathlib import Path
from types import SimpleNamespace

from mediaingredientmech.validation import qualified_intake_history as history
from mediaingredientmech.validation import semantic_owner_transition as owners

intake, qualification = history.intake, history.qualification
api = intake.api
KIND = "qualified-december-intake"
CORRECTION = "reviewed-four-owner-correction-after-qualified-intake-v1"


def original_operator(consumer_root, read, reference):
    """Reopen either the same-program evidence or the complete recorded historical compiler as portable bytes."""
    source = qualification.QUALIFICATION_MODULE
    current_source = history.publication.FrozenFile.capture(Path(qualification.__file__)).content
    current = history.publication._CAPTURE
    current_pins = {path: api.sha(value[0]) for path, value in current.files.items()}
    operator = history.OriginalInputs(reference["identity"]["root"], read)
    if (
        reference["module_sha256"] == api.sha(current_source)
        and reference["captured_original_files"] == current_pins
    ):
        api.keys(
            reference,
            {"identity", "module_sha256", "captured_original_runtime", "captured_original_files"},
        )
        intake.require(
            reference["captured_original_runtime"] == current.runtime,
            "qualification runtime differs",
        )
        # Preserve the same-program historical packet's original 47-member contract.
        revision = reference["identity"]["head"]
        mode = api.git(
            consumer_root,
            "--no-replace-objects",
            "ls-tree",
            "--format=%(objectmode)",
            revision,
            "--",
            source,
        )
        intake.require(mode.strip() == b"100644", "nonregular or absent Git input: " + source)
        intake.require(
            operator.read(source, reference["module_sha256"])
            == api.git(
                consumer_root, "--no-replace-objects", "cat-file", "blob", revision + ":" + source
            )
            == current_source,
            "original qualification module differs",
        )
        for name, pin in current_pins.items():
            operator.read(name, pin)
    else:
        pins = qualification.historical_operator_members(api, reference, current.runtime)
        qualification.verify_operator_members(
            api, consumer_root, reference["identity"]["head"], operator, pins
        )
    return operator


def section(consumer_root, read, reference):
    """Collect the same original references in the freezer and the independent reader."""
    qmanifest, prepared = history.original_qualification(consumer_root, read, reference)
    root = reference["identity"]["root"]
    files = history.OriginalInputs(root, read)
    old = prepared["predecessor"]
    historical = history.OriginalInputs(qmanifest["historical_four_root"], read)
    facts = files.ref({"path": qualification.PROOF, "sha256": qualification.PROOF_SHA})
    original = historical.ref(qualification.ORIGINAL_REQUEST)
    applied = historical.ref(qualification.ORIGINAL_RECEIPT)
    staged = historical.ref(applied["manifest"])
    intake.require(
        qmanifest["source_state_proof"]
        == {"path": qualification.PROOF, "sha256": qualification.PROOF_SHA}
        and qmanifest["current_mapping_decisions"]
        == {"path": qualification.DECISIONS, "sha256": qualification.DECISIONS_SHA}
        and qmanifest["historical_four_request"]
        == staged["request"]
        == qualification.ORIGINAL_REQUEST
        and qmanifest["historical_four_receipt"] == qualification.ORIGINAL_RECEIPT
        and original["identity"]["root"] == applied["root"] == qmanifest["historical_four_root"]
        and applied["state"] == "COMPLETE"
        and not applied["recovery_required"]
        and not applied["release_approval_added"]
        and original["predecessor"] == applied["predecessor"] == staged["predecessor"] == old
        and qmanifest["source_context"] == original["source_context"]
        and qmanifest["native_owners"] == prepared["native_owners"] == 9980
        and qmanifest["owner_inventory_sha256"]
        == prepared["owner_inventory_sha256"]
        == intake.scope.CATALOG
        and qmanifest["maintained_file_sha256"] == prepared["source_sha256"]
        and qmanifest["selected_owners"] == list(qualification.OWNERS)
        and qmanifest["authorized_only_after_acceptance"] == qualification.ACTION
        and qmanifest["release_approval"] is False
        and qmanifest["source_binding_edges"] == 0
        and qmanifest["maintained_writes"] == [],
        "original four-owner, intake, or qualification provenance differs",
    )
    original_context = historical.ref(original["source_context"])
    identity = qmanifest["historical_four_identity"]
    intake.require(
        all(identity[k] == original["identity"][k] for k in ("origin", "root", "repository")),
        "historical four-owner repository identity differs",
    )
    api.git(
        consumer_root, "merge-base", "--is-ancestor", original["identity"]["head"], identity["head"]
    )
    prior = history.OriginalInputs(old["identity"]["root"], read)
    old_stage = prior.ref(old["manifest"])
    old_application = prior.ref(old["receipt"])
    intake.require(
        old_application["manifest"] == old["manifest"] and old_stage["producer"] == old["producer"],
        "original source endpoint differs",
    )
    start = old_stage["publication_beforeimages"]
    finish = reference["publication_beforeimages"]
    interval = history.verify(consumer_root, root, read, start, finish)
    source_records = owners._git_baseline_owners(consumer_root, intake.scope.HEAD)
    source_pins = owners.hashes(source_records)
    intake.require(
        facts["source_qualification_granted"] is False
        and facts["four_owner_request"] == qualification.ORIGINAL_REQUEST
        and facts["four_owner_application"] == qualification.ORIGINAL_RECEIPT
        and facts["current_source_sha256"] == prepared["source_sha256"]
        and facts["shared_predecessor_sha256"] == qualification.json_sha(old)
        and facts["historical_review_refs_sha256"]
        == qualification.json_sha(old["historical_reviews"])
        and facts["source_context_sha256"] == original["source_context"]["sha256"],
        "qualification does not bind its original source state",
    )
    for operation in original["operations"]:
        historical.read(operation["proposal"]["path"], operation["proposal"]["sha256"])
    scientific = qualification.four_operations(original["operations"], facts["owners"], source_pins)
    final = qualification.current_holds(
        files.read(history.publication.CANONICAL, finish[history.publication.CANONICAL]),
        files.ref({"path": qualification.DECISIONS, "sha256": qualification.DECISIONS_SHA}),
        facts["owners"],
    )
    intake.require(
        qmanifest["current_canonical_obligations"] == final
        and {k: prepared["source_sha256"][k] for k in intake.successor.PUBLICATION} == finish
        and intake.transition.inventory_digest(source_pins) == intake.scope.CATALOG,
        "qualified owner, canonical obligations or publication snapshots differ",
    )
    operator = original_operator(consumer_root, read, qmanifest["qualification_producer"])
    selector = files.ref(prepared["selector"])
    original_drafts = {
        ref["path"]: ref["sha256"]
        for step in selector["steps"]
        for ref in (step["authorized_dry_run"], step["application"])
    }
    intake.require(
        len(original_drafts) == 34, "original pairs must contain distinct native receipts"
    )
    groups: dict[str, dict[str, str | None]] = {}

    def add_group(origin, pins):
        group = groups.setdefault(origin, {})
        for name, pin in pins.items():
            intake.require(
                name not in group or group[name] == pin, "contradictory original source groups"
            )
            group[name] = pin

    add_group(root, {**source_pins, **prepared["source_sha256"], **files.pins})
    add_group(
        root,
        {
            ref["path"]: ref["sha256"]
            for ref in (
                reference["receipt"],
                reference["manifest"],
                qmanifest["expanded_manifest"],
                qmanifest["expanded_application"],
                prepared["component_application"],
                prepared["lineage"],
            )
        },
    )
    add_group(prepared["source_drafts_root"], original_drafts)
    add_group(historical.root, historical.pins)
    add_group(prior.root, prior.pins)
    add_group(operator.root, operator.pins)
    return {
        "old": old,
        "history": interval,
        "baseline_records": source_records,
        "source_context": original_context,
        "operations": scientific,
        "pins": facts["owners"],
        "obligations": final,
        "qualification": qmanifest,
        "protected_cas_owners": prepared["protected_cas_owner_sha256"],
        "required_groups": groups,
        "original_drafts_root": prepared["source_drafts_root"],
    }


def check_groups(recorded, required, drafts_root):
    """Compare the declared native predecessor groups with the independently reopened inputs."""
    intake.require(
        isinstance(recorded, dict) and recorded.get(drafts_root) == required[drafts_root],
        "original dry-run/application group differs",
    )
    for origin, pins in required.items():
        group = recorded.get(origin)
        intake.require(
            isinstance(group, dict)
            and all(name in group and group[name] == pin for name, pin in pins.items()),
            "declared predecessor group omits an original file state",
        )


def verify(
    steps,
    read,
    original_owners,
    original_ledgers,
    actual_owners,
    actual_ledgers,
    physical,
    old_canonical,
    before,
):
    """Reconstruct the real old chain, the intake and only then the new four corrections."""
    intake.require(
        len(steps) >= 3
        and len(steps) <= intake.successor.MAX_SUCCESSOR_ANCESTRY + 2
        and steps[-2]["kind"] == KIND
        and steps[-1]["kind"] == "curation",
        "complete qualified owner chain required",
    )
    bridge, last = steps[-2:]
    api.keys(bridge, {"kind", "root", "reference"})
    selector = bridge["reference"]
    intake.require(bridge["root"] == selector["identity"]["root"], "qualified bridge root differs")
    prior = section(physical, read, selector)
    parent = prior["old"]
    previous_step = steps[-3]
    intake.require(
        previous_step["kind"] == "curation"
        and previous_step["root"] == parent["identity"]["root"]
        and previous_step["manifest"] == parent["manifest"]
        and previous_step["receipt"] == parent["receipt"]
        and not any(
            Path(first["root"]).is_relative_to(Path(second["root"]))
            or Path(second["root"]).is_relative_to(Path(first["root"]))
            for index, first in enumerate(steps)
            for second in steps[index + 1 :]
        ),
        "qualified starting endpoint is not the actual preceding correction",
    )
    old_owners = owners._git_baseline_owners(physical, intake.BASE)
    old_ids = {p: intake.scope._tracked(physical, intake.BASE, p) for p in owners.LEDGERS}
    original = owners.verify_owner_steps(
        steps[:-2], read, original_owners, original_ledgers, old_owners, old_ids, physical
    )
    interval = prior["history"]
    intake.require(
        interval["publication_snapshots"][0]["sha256_by_path"][history.publication.CANONICAL]
        == api.sha(old_canonical)
        and interval["publication_snapshots"][-1]["sha256_by_path"] == before,
        "current canonical or historical stable publication interval differs",
    )
    prepared = prior["baseline_records"]
    new_ids = {p: intake.scope._tracked(physical, intake.scope.HEAD, p) for p in owners.LEDGERS}
    intake.require(actual_ledgers == new_ids, "four-owner source changed the qualified ledgers")
    correction = _four(
        last, read, physical, selector, prior, original, actual_owners, new_ids, before
    )
    return {
        **original,
        "owners": actual_owners,
        "ledgers": actual_ledgers,
        "operations": correction["operations"],
        "predecessor_owners": prepared,
        "source_operations": [*original["source_operations"], *correction["operations"]],
        "corrections": [
            *original["corrections"],
            {
                "root": bridge["root"],
                "operations": [],
                "before": owners.hashes(old_owners),
                "after": owners.hashes(prepared),
                "selected_before": {},
            },
            correction,
        ],
        "retained_contexts": [
            *original["retained_contexts"],
            {"kind": KIND, "root": bridge["root"], "history": interval},
            correction["context"],
        ],
        "qualified_obligations": prior["obligations"],
        "protected_cas_owners": prior["protected_cas_owners"],
        "required_groups": prior["required_groups"],
        "original_drafts_root": prior["original_drafts_root"],
    }


def _four(
    step, read, physical, selector, qualified, original, current, ledgers, publication_before
):
    api.keys(step, {"kind", "root", "request", "manifest", "receipt", "afterimages"})
    root = step["root"]
    source = history.OriginalInputs(root, read)
    manifest = source.ref(step["manifest"])
    source.pins.update(manifest["inputs"])
    request, receipt = source.ref(step["request"]), source.ref(step["receipt"])
    api.git(
        physical,
        "merge-base",
        "--is-ancestor",
        selector["identity"]["head"],
        request["identity"]["head"],
    )
    before = qualified["baseline_records"]
    pins = owners.hashes(before)
    intake.require(
        receipt["capability"] == manifest["capability"] == request["capability"] == CORRECTION
        and receipt["schema_version"]
        == manifest["schema_version"]
        == request["schema_version"]
        == 1
        and receipt["state"] == "COMPLETE"
        and manifest["state"] == "PREPARED_CANDIDATE_ONLY"
        and receipt["recovery_required"]
        is receipt["release_approval_added"]
        is manifest["release_approval_added"]
        is False
        and root == receipt["root"] == manifest["root"] == request["identity"]["root"]
        and receipt["manifest"] == step["manifest"]
        and manifest["request"] == step["request"]
        and request["identity"] == manifest["identity"]
        and request["predecessor"] == receipt["predecessor"] == manifest["predecessor"] == selector
        and request["target_inventory"] == manifest["before_inventory"] == pins
        and manifest["ledger_sha256"] == owners.hashes(ledgers)
        and receipt["outputs"] == manifest["outputs"]
        and manifest["after_inventory"] == owners.hashes(current)
        and receipt["publication_beforeimages"]
        == manifest["publication_beforeimages"]
        == publication_before
        and not manifest["moves"]
        and not receipt["retired_sources"],
        "completed four-owner application differs",
    )
    for path, pin in manifest["inputs"].items():
        source.read(path, pin)
    expected_files = {
        **pins,
        **owners.hashes(ledgers),
        **publication_before,
        **{
            p: api.sha(intake.scope._tracked(physical, intake.scope.HEAD, p))
            for p in (*api.AGGREGATES, intake.successor.MARKER)
        },
    }
    recovery = receipt["beforeimages"]
    intake.require(set(recovery) == set(expected_files), "incomplete original recovery inventory")
    for path, pin in expected_files.items():
        ref = recovery[path]
        intake.require(
            (pin is None and ref is None)
            or (ref and ref["sha256"] == pin and api.sha(source.read(ref["path"], pin)) == pin),
            "original four-owner recovery bytes differ",
        )
    selected = qualification.four_operations(request["operations"], qualified["pins"], pins)
    current_records, _ = owners._records(current, ledgers)
    original_records = {path: api.load_yaml(raw) for path, raw in before.items()}
    original_index = owners.build_record_index(original_records)
    payloads, expected_current, outputs, before_selected = [], dict(before), {}, {}
    for mid, operation in selected.items():
        old = qualified["operations"][mid]
        intake.require(
            all(
                operation[k] == old[k]
                for k in ("residual_holds", "rejected_identifiers", "rejected_labels")
            ),
            "source correction changed its reviewed limits",
        )
        path = operation["before"]["path"]
        before_selected[mid] = before[path]
        raw = source.read(operation["proposal"]["path"], operation["proposal"]["sha256"])
        proposed, previous = api.load_yaml(raw), original_records[path]
        delta = intake.successor._validate_change(
            SimpleNamespace(root=physical, request=request), operation, previous, proposed
        )
        if proposed["identifier"] != previous["identifier"]:
            identifier = proposed["identifier"]
            intake.require(
                all(
                    name == path
                    for name, record in original_records.items()
                    if record["identifier"] == identifier
                )
                and all(name == path for name in original_index.aliases.get(identifier, ())),
                "qualified identifier belongs to another source owner",
            )
        for ref in operation["evidence"]:
            source.read(ref["path"], ref["sha256"])
        intake.require(
            proposed == current_records[path] and proposed["mim_id"] == previous["mim_id"] == mid,
            "verified four-owner proposal differs from current owner",
        )
        expected_current[path] = outputs[path] = raw
        payloads.append(
            {
                "mim_id": mid,
                "before_path": path,
                "after_path": path,
                "before": previous,
                "after": proposed,
                "delta": delta,
                **{
                    k: operation[k]
                    for k in (
                        "issues",
                        "evidence",
                        "inherited_holds",
                        "residual_holds",
                        "rejected_identifiers",
                        "rejected_labels",
                    )
                },
                "predecessor": selector,
                "source_context_sha256": request["source_context"]["sha256"],
                "current_canonical_obligations": qualified["obligations"][mid],
            }
        )
    intake.require(
        current == expected_current, "four-owner current population has an unexplained change"
    )
    extras = (*api.AGGREGATES, intake.successor.MARKER)
    for path in extras:
        ref = step["afterimages"][path]
        outputs[path] = source.read(ref["path"], ref["sha256"])
    stage = Path(step["manifest"]["path"]).parent.as_posix()
    intake.require(
        step["manifest"]["path"] == stage + "/manifest.json"
        and manifest["outputs"] == owners.hashes(outputs)
        and step["afterimages"]
        == {
            p: {"path": stage + "/candidate/" + p, "sha256": api.sha(raw)}
            for p, raw in outputs.items()
        }
        and all(
            source.read(ref["path"], ref["sha256"]) == outputs[p]
            for p, ref in step["afterimages"].items()
        )
        and api.document(outputs[intake.successor.MARKER])
        == {
            "schema_version": 1,
            "capability": CORRECTION,
            "root": root,
            "request": step["request"],
            "predecessor": selector,
        },
        "staged qualified correction output or marker differs",
    )
    events = [
        {"kind": "write", "path": p, "sha256": api.sha(raw)}
        for p, raw in outputs.items()
        if api.sha(raw) != expected_files[p]
    ]
    intake.require(
        receipt["completed_operations"] == events, "qualified correction operation order differs"
    )
    owners._aggregate_check(outputs, current_records, physical)
    prior_context = original["retained_contexts"][-1]["original_native_reviews"]["context"]
    original_source_context = source.ref(request["source_context"])
    intake.require(
        original_source_context
        == qualified["source_context"]
        == original["retained_contexts"][-1]["context"],
        "original source context differs",
    )
    context = {
        "capability": CORRECTION,
        "root": root,
        "identity": request["identity"],
        "predecessor": selector,
        "complete_before_inventory": pins,
        "source_context": original_source_context,
        "historical_obligations": prior_context["historical_obligations"],
        "operations": list(selected),
        "publication_beforeimages": publication_before,
        "current_canonical_obligations": qualified["obligations"],
    }
    loaded = SimpleNamespace(
        root=physical,
        head=request["identity"]["head"],
        inputs=source,
        request=request,
        context=context,
        payloads=payloads,
        operations=selected,
    )
    intake.successor._admitted(loaded)
    ref = receipt["acceptance"]
    source.ref(ref)
    intake.require(
        intake.successor._acceptance(
            loaded,
            SimpleNamespace(
                content=source.read(step["manifest"]["path"], step["manifest"]["sha256"]),
                path=physical / step["manifest"]["path"],
            ),
            ref["path"],
        )
        == ref,
        "original technical acceptance differs",
    )
    return {
        "root": root,
        "operations": request["operations"],
        "before": pins,
        "after": owners.hashes(current),
        "selected_before": before_selected,
        "context": {
            "kind": "curation",
            "root": root,
            "context": original_source_context,
            "operations": request["operations"],
            "original_native_reviews": {
                "context": context,
                "payloads": payloads,
                "references": [
                    {"mim_id": mid, "primary": o["primary"], "skeptic": o["skeptic"]}
                    for mid, o in selected.items()
                ],
                "role": "original corrective decisions and holds; no current release approval",
            },
        },
    }
