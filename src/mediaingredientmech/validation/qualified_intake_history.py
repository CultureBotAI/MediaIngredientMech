"""Reconstruct the December source-intake interval from original receipts and MIM Git blobs."""

from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

from mediaingredientmech.curate import expanded_source_qualification as qualification
from mediaingredientmech.curate import intake_source_expansion as intake
from mediaingredientmech.curate import stable_sssom_publication as publication
from mediaingredientmech.export.reviewed_sssom import read_sssom

TERMINAL_MAPPING_REVIEW = "f4efc551e4b1086ddd2f21418613c97976b378bc"
RELEASE_SELECTION = "reports/successor_sssom_20261208/release-selection.json"


class OriginalInputs:
    """Read a named original acquisition via the evidence reader, including private receipt pairs."""

    def __init__(self, original_root, read, pins=None):
        self.root = original_root
        self._read = read
        self.pins = dict(pins or {})

    def read(self, name, expected=None):
        intake.api.relative(name)
        if expected is None:
            intake.require(name in self.pins, "unbound portable acquisition member: " + name)
            expected = self.pins[name]
        intake.require(
            self.pins.setdefault(name, expected) == expected, "contradictory acquisition pin"
        )
        reference = {"path": name, "sha256": expected}
        raw = self._read(self.root, reference)
        intake.require(intake.api.sha(raw) == expected, "portable input digest differs")
        return raw

    def ref(self, reference):
        intake.api.keys(reference, {"path", "sha256"})
        raw = self.read(reference["path"], reference["sha256"])
        return intake.api.document(raw)

    def review(self, role):
        self.read(role["path"], role["sha256"])
        self.read(str(Path(role["path"]).with_name("review.md")), role["markdown_sha256"])


def original_producer(consumer_root, files, prepared, field_manifest):
    """Retain both preparations' shared original producer as portable evidence."""
    identity = prepared["source_acquisition"]
    pins = prepared["source_producer"]
    field = field_manifest["producer"]
    intake.require(
        identity == field_manifest["acquisition"]
        and identity["root"] == files.root
        and identity["head"] == intake.scope.HEAD
        and isinstance(pins, dict)
        and len(pins) == 29
        and pins == field["native_files"]
        and prepared["runtime"] == field["runtime"],
        "original intake and component producer identities differ",
    )
    git = intake.api.git
    entries = git(consumer_root, "ls-tree", "-z", identity["head"], "--", *pins)
    original = {}
    for entry in entries.split(b"\0"):
        if entry:
            metadata, path = entry.split(b"\t", 1)
            mode, kind, object_id = metadata.decode().split()
            intake.require(mode in {"100644", "100755"} and kind == "blob", "non-file producer")
            original[path.decode()] = object_id
    intake.require(original.keys() == pins.keys(), "original intake producer Git files differ")
    for name, pin in pins.items():
        recorded = files.read(name, pin)
        intake.require(
            recorded == git(consumer_root, "cat-file", "blob", original[name]),
            "original intake producer differs from its Git revision: " + name,
        )


def original_qualification(consumer_root, read, reference):
    """Read both completed acceptances and replay their exact, independently scoped native votes."""
    api = intake.api
    source = reference["identity"]["root"]
    files = OriginalInputs(source, read)
    api.keys(
        reference,
        {
            "kind",
            "identity",
            "manifest",
            "receipt",
            "publication_beforeimages",
            "historical_reviews",
        },
    )
    intake.require(
        reference["kind"] == qualification.CAPABILITY
        and reference["manifest"]["path"] == qualification.MANIFEST
        and reference["receipt"]["path"] == qualification.APPLICATION,
        "select the completed four-owner source qualification",
    )
    qmanifest, qualified = files.ref(reference["manifest"]), files.ref(reference["receipt"])
    intake.require(
        qualified.get("state") == "COMPLETE" and isinstance(qualified.get("acceptance"), dict),
        "completed qualification and its acceptance required",
    )
    intake.require(
        qmanifest["schema_version"] == 1
        and qmanifest["state"] == "PREPARED"
        and qmanifest["capability"] == qualification.CAPABILITY
        and qmanifest["source_identity"] == reference["identity"]
        and qualified
        == {
            "schema_version": 1,
            "state": "COMPLETE",
            "capability": qualification.CAPABILITY,
            "root": source,
            "manifest": reference["manifest"],
            "acceptance": qualified["acceptance"],
            "authorized_action": qualification.ACTION,
            "maintained_writes": [],
            "release_approval": False,
            "source_binding_edges": 0,
        }
        and qmanifest["expanded_manifest"]
        == {"path": intake.MANIFEST, "sha256": qualification.EXPANSION_MANIFEST_SHA}
        and qmanifest["expanded_application"]["path"] == intake.APPLICATION,
        "qualified source receipt or expansion selection differs",
    )
    prepared, accepted = (
        files.ref(qmanifest["expanded_manifest"]),
        files.ref(qmanifest["expanded_application"]),
    )
    intake.require(
        prepared["source_acquisition"] == reference["identity"]
        and qmanifest["historical_native_predecessor"] == prepared["predecessor"]
        and reference["historical_reviews"] == prepared["predecessor"]["historical_reviews"]
        and accepted
        == {
            "schema_version": 1,
            "state": "COMPLETE",
            "capability": intake.CAPABILITY,
            "root": source,
            "manifest": qmanifest["expanded_manifest"],
            "acceptance": accepted["acceptance"],
            "authorized_action": intake.ACTION,
            "historical_component_authority": None,
            "source_binding_edges": 0,
            "release_approval": False,
            "maintained_writes": [],
        },
        "intake application or historical-source selection differs",
    )
    field = files.ref(prepared["component_application"])
    field_manifest = files.ref(field["manifest"])
    original_producer(consumer_root, files, prepared, field_manifest)
    loaded = SimpleNamespace(root=consumer_root, inputs=files, head=intake.scope.HEAD)
    scientists = set()
    for name in ("primary", "skeptic"):
        report = intake.successor._review(loaded, field_manifest[name], scientific=True)[0]
        scientists.add(report["reviewer"]["identity"])
    files.review(accepted["acceptance"])

    class IntakeVote(SimpleNamespace):
        target = intake.Acquisition.target

    vote = IntakeVote()
    vote.inputs, vote.loaded, vote.scientists, vote.scoped = files, loaded, scientists, field
    intake.require(
        intake.Acquisition.acceptance(cast(Any, vote), accepted["acceptance"]["path"])
        == accepted["acceptance"],
        "original whole-source acceptance differs",
    )
    acceptance = intake.successor._review(loaded, accepted["acceptance"], scientific=False)[0]
    files.review(qualified["acceptance"])
    qvote = SimpleNamespace(
        root=consumer_root,
        inputs=files,
        source=intake,
        expanded=SimpleNamespace(identity=reference["identity"]),
        reviewers=scientists,
        expansion_ref=qmanifest["expanded_application"],
        intake_finished=intake.rr.timestamp(acceptance["finished_at"]),
    )
    intake.require(
        qualification.Qualification.acceptance(
            cast(Any, qvote), qualified["acceptance"]["path"], reference["manifest"]["sha256"]
        )
        == qualified["acceptance"],
        "original qualified-source acceptance differs",
    )
    return qmanifest, prepared


def publication_states(consumer_root):
    """Include mapping-only commits and both originally absent files on the genuine first parent."""
    git = intake.api.git
    revisions = [
        intake.BASE,
        *git(
            consumer_root,
            "rev-list",
            "--first-parent",
            "--reverse",
            intake.BASE + ".." + intake.scope.HEAD,
            "--",
            *publication.OUTPUTS,
        )
        .decode()
        .splitlines(),
    ]
    cached = {}
    snapshots: list[dict] = []
    for revision in revisions:
        pins = dict.fromkeys(publication.OUTPUTS)
        tree = git(consumer_root, "ls-tree", "-rz", revision, "--", *publication.OUTPUTS)
        for line in tree.split(b"\x00")[:-1]:
            metadata, name = line.split(b"\t", 1)
            mode, kind, oid = metadata.decode().split()
            path = name.decode()
            intake.require(
                mode == "100644" and kind == "blob" and path in pins, "invalid mapping member"
            )
            if oid not in cached:
                cached[oid] = intake.api.sha(git(consumer_root, "cat-file", "blob", oid))
            pins[path] = cached[oid]
        if not snapshots or snapshots[-1]["sha256_by_path"] != pins:
            snapshots.append({"revision": revision, "sha256_by_path": pins})
    return snapshots


def checked_mapping_review(consumer_root, canonical, ledger):
    """Bind each actual before-publication row to the committed December review selection."""

    def get(name):
        return intake.scope._tracked(consumer_root, TERMINAL_MAPPING_REVIEW, name)

    selection = intake.api.document(get(RELEASE_SELECTION))
    intake.require(
        selection["kind"] == "mim-reviewed-successor/v1"
        and selection["source_sha256"] == intake.api.sha(canonical)
        and selection["mapping_review_sha256"] == qualification.DECISIONS_SHA
        and intake.api.sha(ledger) == qualification.DECISIONS_SHA
        and ledger == get(qualification.DECISIONS)
        and canonical == get(publication.CANONICAL),
        "terminal December mapping review does not select the original canonical bytes",
    )
    report = intake.api.document(ledger)
    intake.require(
        report["source_sha256"] == selection["source_sha256"]
        and report["source_sssom"] == publication.CANONICAL,
        "December review source differs",
    )
    counts = {"SUPPORTED": 0, "WITHHOLD": 0}
    rows = read_sssom(Path(publication.CANONICAL), content=canonical)[2]
    for position, (row, decision) in enumerate(zip(rows, report["decisions"], strict=True), 1):
        action = decision["disposition"]
        intake.require(
            decision["source_position"] == position
            and decision["row_sha256"] == intake.api.digest(row)
            and action in counts,
            "December canonical row or disposition differs",
        )
        counts[action] += 1
    for field, filename in (
        ("companion_review_sha256", "companion-review.json"),
        ("policy_review_sha256", "policy-review.json"),
    ):
        path = str(Path(RELEASE_SELECTION).with_name(filename))
        intake.require(
            intake.api.sha(get(path)) == selection[field], "original review companion differs"
        )
    return counts


def verify(consumer_root, acquisition_root, read, prior_publication, final_publication):
    """Verify the existing source-draft and mapping history without assigning publication authority."""
    api = intake.api
    inputs = OriginalInputs(acquisition_root, read)
    manifest = inputs.ref({"path": intake.MANIFEST, "sha256": qualification.EXPANSION_MANIFEST_SHA})
    lineage = inputs.ref(manifest["lineage"])
    selected = inputs.ref(manifest["selector"])
    intake.require(
        manifest["source_acquisition"]["root"] == acquisition_root
        and manifest["source_acquisition"]["head"]
        == selected["candidate"]
        == lineage["candidate"]
        == intake.scope.HEAD
        and lineage["predecessor"] == manifest["archive_identity"]["head"] == intake.BASE
        and manifest["lineage"] == {"path": intake.TRANSITION, "sha256": intake.TRANSITION_SHA}
        and manifest["selector"] == {"path": intake.SELECTOR, "sha256": intake.SELECTOR_SHA}
        and manifest["historical_component_authority"] is None
        and manifest["source_binding_edges"] == 0
        and manifest["release_approval"] is False,
        "portable December source history selects a different original source",
    )
    git = api.git
    git(consumer_root, "merge-base", "--is-ancestor", intake.scope.HEAD, "HEAD")
    paths = (
        "data/ingredients",
        *api.AGGREGATES,
        *intake.successor.LEDGERS,
        intake.successor.MARKER,
    )
    revisions = (
        git(
            consumer_root,
            "rev-list",
            "--first-parent",
            "--reverse",
            intake.BASE + ".." + intake.scope.HEAD,
            "--",
            *paths,
        )
        .decode()
        .splitlines()
    )
    steps = {s["revision"]: s for s in lineage["source_steps"]}
    intake.require(
        revisions == [s["revision"] for s in lineage["source_steps"]]
        and len(revisions) == len(steps) == 18
        and [rev for rev in revisions if rev != intake.scope.FIX]
        == [s["revision"] for s in selected["steps"]],
        "portable inventory change sequence differs",
    )
    originals = OriginalInputs(manifest["source_drafts_root"], read)
    canonical_receipts = {}
    for step in selected["steps"]:
        intake.compare_original(consumer_root, originals, step, steps[step["revision"]])
        claims = originals.ref(step["application"])["draft_sha256"]
        if publication.CANONICAL in claims:
            canonical_receipts[step["revision"]] = claims[publication.CANONICAL]
    snapshots = publication_states(consumer_root)
    changed_canonical = {
        s["revision"]: s["sha256_by_path"][publication.CANONICAL] for s in snapshots[1:-1]
    }
    intake.require(
        snapshots == lineage["publication_snapshots"]
        and snapshots[0]["sha256_by_path"] == prior_publication
        and snapshots[-1]["sha256_by_path"] == final_publication
        and snapshots[-1]["revision"] == TERMINAL_MAPPING_REVIEW
        and all(canonical_receipts.get(rev) == pin for rev, pin in changed_canonical.items()),
        "original inventory and reviewed publication phases do not join",
    )
    gap = lineage["receipt_coverage"]
    missing = gap["historical_owner_postimages"]["missing"]
    field = intake.scope
    before = field._tracked(consumer_root, field.OLD, field.OWNER)
    after = field._tracked(consumer_root, field.FIX, field.OWNER)
    fix_changes = set(
        git(
            consumer_root,
            "diff",
            "--no-renames",
            "--name-only",
            "-z",
            field.FIX + "^1",
            field.FIX,
            "--",
            *paths,
        )
        .decode()
        .split("\0")
    ) - {""}
    field.scope_delta(
        *map(
            intake.transition.load_record,
            (before, after, field._tracked(consumer_root, field.HEAD, field.PART)),
        )
    )
    field_application = inputs.ref(manifest["component_application"])
    field_prepared = inputs.ref(field_application["manifest"])
    field_observation = inputs.ref({"path": field.OBSERVATION, "sha256": field.OBSERVATION_SHA})
    intake.require(
        len(missing) == 1
        and missing[0]["owner"] == field.MIM
        and missing[0]["revision"] == field.FIX
        and missing[0]["path"] == field.OWNER
        and missing[0]["postimage_sha256"] == api.sha(after)
        and fix_changes == {field.OWNER, "data/curated/mapped_ingredients.yaml"}
        and field_observation["original_change"]["preimage_sha256"] == api.sha(before)
        and field_observation["original_change"]["postimage_sha256"] == api.sha(after)
        and field_observation["historical_assessed_owner_edit_application"] is None
        and manifest["component_application"]
        == {"path": field.APPLICATION, "sha256": intake.SCOPE_SHA}
        and field_application["capability"] == field.CAPABILITY
        and field_application["state"] == "COMPLETE"
        and field_application["authorized_effect"] == field.SCOPE_ACTION
        and field_application["historical_application_authority"] is None
        and field_application["whole_intake_admission"]
        is field_application["release_approval"]
        is False,
        "original unassessed component edit differs",
    )
    loaded = SimpleNamespace(root=consumer_root, inputs=inputs, head=field.HEAD)
    reviewers = []
    for name, role in (
        ("primary", field_prepared["primary"]),
        ("skeptic", field_prepared["skeptic"]),
        ("technical", field_application["acceptance"]),
    ):
        technical = name == "technical"
        report, target, assessment, dims, source_inputs = intake.successor._review(
            loaded, role, scientific=not technical
        )
        selected_path = field.MANIFEST if technical else field.PAYLOAD
        selected_pin = (
            field_application["manifest"]["sha256"]
            if technical
            else field_prepared["payload_sha256"]
        )
        evidence = {e["evidence_id"]: e for e in report["evidence"]}
        intake.require(
            source_inputs.get(selected_path) == selected_pin
            and target["path"] == selected_path
            and dims
            == {
                "action": field.APPLY_ACTION if technical else field.SCOPE_ACTION,
                "owner": field.MIM,
                "selection": "prepared" if technical else field.MIM,
                "held_mapping": "868:WITHHOLD",
                "original_assessed_application": "absent",
                "effective": "present_only",
            }
            and any(
                evidence[key]["reference"] == selected_path
                and evidence[key].get("snapshot_sha256") == selected_pin
                and evidence[key]["support"] == "supports"
                for key in assessment["evidence_ids"]
            )
            and (
                name == "primary"
                or (
                    report["reviewer"]["independence"] == "independent"
                    and report["reviewer"].get("independence_basis")
                )
            ),
            "original component review lacks its present-only disposition",
        )
        reviewers.append(report["reviewer"]["identity"])
    intake.require(len(set(reviewers)) == 3, "original component roles are not distinct")
    protected = manifest["protected_cas_owner_sha256"]
    intake.require(
        len(protected) == 7
        and protected == lineage["protected_cas_owner_sha256"]
        and all(
            api.sha(field._tracked(consumer_root, intake.BASE, name)) == pin
            for name, pin in protected.items()
        )
        and not git(
            consumer_root,
            "rev-list",
            "--first-parent",
            intake.BASE + ".." + field.HEAD,
            "--",
            *protected,
        ).strip(),
        "protected CAS owner changed in the intake history",
    )
    coverage = gap["registry_appends"]
    registry, lifecycle = intake.successor.LEDGERS
    registry_steps = (
        git(
            consumer_root,
            "rev-list",
            "--first-parent",
            intake.BASE + ".." + field.HEAD,
            "--",
            registry,
        )
        .decode()
        .splitlines()
    )
    intake.require(
        coverage
        == {
            "complete": True,
            "matched": len(registry_steps),
            "missing_revisions": [],
            "total": len(registry_steps),
        }
        and len(registry_steps) == 16
        and set(registry_steps) <= {s["revision"] for s in selected["steps"]}
        and not git(
            consumer_root,
            "rev-list",
            "--first-parent",
            intake.BASE + ".." + field.HEAD,
            "--",
            lifecycle,
        ).strip(),
        "registry changes lack original intake coverage",
    )
    canonical = intake.scope._tracked(consumer_root, intake.scope.HEAD, publication.CANONICAL)
    ledger = read(
        acquisition_root, {"path": qualification.DECISIONS, "sha256": qualification.DECISIONS_SHA}
    )
    return {
        "source_first_parent_steps": len(steps),
        "original_source_application_pairs": len(selected["steps"]),
        "publication_snapshots": snapshots,
        "mapping_changes_with_original_source_receipts": changed_canonical,
        "terminal_mapping_review": {
            "revision": TERMINAL_MAPPING_REVIEW,
            "counts": checked_mapping_review(consumer_root, canonical, ledger),
        },
        "historical_component_application": None,
        "release_approval": False,
    }
