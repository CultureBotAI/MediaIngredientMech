"""Qualify the December inventory as the starting source for four reviewed corrections."""

import argparse
import copy
import csv
import fcntl
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace

from mediaingredientmech.curate import stable_sssom_publication as publication

CAPABILITY = "december-four-owner-source-predecessor-v1"
DIRECTORY = "reports/qualified_four_owner_source_20261209"
MANIFEST = DIRECTORY + "/prepared.json"
APPLICATION = DIRECTORY + "/application.json"
PROOF = "reports/successor_sssom_20261208/primary-grounding-intake/source-predecessor-state.json"
PROOF_SHA = "911e71d97ad610f44c83a948eba43104992b31c19a4c06b819a30480804f1271"
EXPANSION_MANIFEST_SHA = "a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e"
ORIGINAL_REQUEST = {
    "path": ".temp/four-owner-successor-assessed-0a3dd6fe-v1/ASSESSED-REQUEST.json",
    "sha256": "b77759b4186396de912305dac125341cdc7add6b454945f1061f7c7cdf40fcb6",
}
ORIGINAL_RECEIPT = {
    "path": ".temp/four-owner-successor-application-0a3dd6fe-reboot-20261119-v2/application.json",
    "sha256": "e295dfa880ee349e1549d3b51654c7d7d1fa4948e074ec5f7e32d486bd6440c7",
}
DECISIONS = "reports/successor_sssom_20261208/mapping-review.json"
DECISIONS_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
OWNERS = ("MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288")
TARGET = "expanded-source-for-four-corrections"
ACTION = "qualify_existing_source_for_four_correction_requests"
LIMITS = {
    "action": ACTION,
    "correction_application": "separate_current_review",
    "mapping_authority": "none",
    "release_authority": "none",
}

# Set by the native private loader to the bytes from which it compiled this module.
_EXECUTED_MODULE: bytes | None = None


def require(condition, message):
    if not condition:
        raise ValueError("Expanded correction source: " + message)


def json_sha(value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def four_operations(ops, selected, owners):
    """Check exact before/proposal identities and native residual holds, including nested objects."""
    actual = {op["mim_id"]: op for op in ops}
    require(len(actual) == len(ops) == len(OWNERS) and set(actual) == set(OWNERS), "wrong owners")
    require(set(selected) == set(OWNERS), "source evidence omits a selected owner")
    for mid, op in actual.items():
        pin = selected[mid]
        require(
            op["before"]["path"] == op["after_path"] == pin["path"]
            and op["before"]["sha256"] == owners[op["before"]["path"]] == pin["before_sha256"]
            and op["proposal"]["sha256"] == pin["proposal"]["sha256"]
            and op["inherited_holds"] == op["residual_holds"]
            and json_sha(op["residual_holds"]) == pin["residual_holds_sha256"],
            "different owner, proposal or residual hold for " + mid,
        )
    return actual


def current_holds(canonical, ledger, selected):
    rows = csv.DictReader(
        (
            line
            for line in io.StringIO(canonical.decode("utf-8"), newline="")
            if not line.startswith("#")
        ),
        delimiter="\t",
    )
    by_owner: dict[str, list[dict[str, object]]] = {mid: [] for mid in selected}
    for position, (row, decision) in enumerate(zip(rows, ledger["decisions"], strict=True), 1):
        mid = row["subject_id"]
        if mid in by_owner:
            require(
                decision["source_position"] == position
                and decision["row_sha256"] == json_sha(row)
                and decision["owner_record"] == selected[mid]["path"],
                "canonical decision or owner differs",
            )
            by_owner[mid].append(
                {
                    "position": position,
                    "row_sha256": decision["row_sha256"],
                    "disposition": decision["disposition"],
                    "predicate": row["predicate_id"],
                    "object_id": row["object_id"],
                }
            )
    require(
        by_owner == {mid: row["current_canonical_rows"] for mid, row in selected.items()},
        "original December canonical obligations changed",
    )
    return by_owner


def review_target(manifest_hash):
    return {
        "target_id": TARGET,
        "kind": "snapshot_row",
        "label": "December source predecessor for four identified owner corrections",
        "path": MANIFEST,
        "selector": "prepared",
        "semantic_digest": {
            "algorithm": "sha256",
            "sha256": manifest_hash,
            "description": "Exact prepared four-owner source predecessor",
        },
        "owner_paths": [
            {
                "repository": "CultureBotAI/MediaIngredientMech",
                "path": MANIFEST,
                "role": "source correction predecessor qualification",
            }
        ],
    }


QUALIFICATION_MODULE = "src/mediaingredientmech/curate/expanded_source_qualification.py"
ORIGINAL_REVISION = "e16099f31eeea8d902698e677a66a8ace5deb7ff"
ORIGINAL_PUBLISHER_FILES = "dff82878d109262f17b5f2b23598114f1f94d3c4e1dce7aaec6ec013196a6f0c"
ORIGINAL_CORRECTION_FILES = {
    QUALIFICATION_MODULE: "cc17d8521bd94aa84b2f92bd7fd144238150c313f1a2d8bb3a2e4c6db0b12d4e",
    "src/mediaingredientmech/curate/qualified_correction_producer.py": "f5af2e618925e9f8b3af41ef96759021147ec95d8ed2f94f6a65d8acd00f4448",
    "src/mediaingredientmech/curate/qualified_correction.py": "f3910b000c8edce10706e65569eb95ba2755a498dedcbca87170d44c47f5bbbf",
    "docs/EXPANDED_SOURCE_CORRECTION.md": "366d73e14121302c1ca02e0995713768f18f1d0c4680ba23cbf5923d01dcebd2",
}


def historical_operator_members(api, reference, runtime):
    """Authorize this original qualification executable and the entire captured runtime."""
    api.keys(
        reference,
        {"identity", "module_sha256", "captured_original_runtime", "captured_original_files"},
    )
    pins = reference["captured_original_files"]
    require(
        reference["identity"]["head"] == ORIGINAL_REVISION
        and reference["captured_original_runtime"] == runtime
        and reference["module_sha256"] == ORIGINAL_CORRECTION_FILES[QUALIFICATION_MODULE]
        and api.digest(pins) == ORIGINAL_PUBLISHER_FILES,
        "unsupported historical qualification operator, file map or runtime",
    )
    return {**pins, **ORIGINAL_CORRECTION_FILES}


def verify_operator_members(api, root, revision, inputs, pins):
    """Cross-check every selected member with the original Git objects in an actual source or portable checkout."""
    api.git(root, "--no-replace-objects", "merge-base", "--is-ancestor", revision, "HEAD")
    for path, digest in pins.items():
        require(
            inputs.read(path, digest)
            == api.git(root, "--no-replace-objects", "cat-file", "blob", revision + ":" + path),
            "qualification input differs from the recorded Git source: " + path,
        )


class OriginalOperator:
    """Refreeze the original code as data; only the trusted local capture executes."""

    def __init__(self, source, capture, implementation, selected=None):
        self.source = source
        self.capture = capture
        self.implementation = implementation
        api = source.api
        self.executing_identity = source.successor._identity(capture.root)
        name = implementation.path.relative_to(capture.root).as_posix()
        require(
            implementation.content
            == api.git(capture.root, "show", self.executing_identity["head"] + ":" + name),
            "qualification producer differs from its recorded Git revision",
        )
        original = self.executing_identity if selected is None else selected["identity"]
        self.inputs = api.Inputs(api.root_path(original["root"], "original qualification operator"))
        self.identity = source.successor._identity(self.inputs.root)
        require(self.identity == original, "original operator identity changed")
        pins = {p: api.sha(raw) for p, (raw, _) in capture.files.items()}
        self.reference = {
            "identity": self.identity,
            "module_sha256": api.sha(implementation.content),
            "captured_original_runtime": capture.runtime,
            "captured_original_files": pins,
        }
        require(
            selected is None or selected == self.reference,
            "current producer differs from original qualification source or runtime",
        )
        self.inputs.read(name, self.reference["module_sha256"])
        require(
            self.inputs.read(name)
            == api.git(self.inputs.root, "show", self.identity["head"] + ":" + name),
            "original qualification module differs from its commit",
        )
        for path, pin in pins.items():
            self.inputs.read(path, pin)
        self.check()

    def check(self):
        self.inputs.verify()
        self.implementation.verify()
        self.capture.verify()
        identity = self.source.successor._identity
        require(
            identity(self.inputs.root) == self.identity
            and identity(self.capture.root) == self.executing_identity,
            "qualification operator checkout changed",
        )


def executing_module(source):
    frozen = source.FrozenFile.capture(Path(__file__).absolute())
    require(
        _EXECUTED_MODULE is not None and frozen.content == _EXECUTED_MODULE,
        "running qualification differs from its captured implementation",
    )
    return frozen


class Qualification:
    def __init__(self, root, historical_root, expansion_sha, *, replay_operator=False):
        self.source = publication._intake_implementation().source
        api = self.source.api
        self.root = api.root_path(root, "expanded source")
        self.inputs = api.Inputs(self.root)
        self.historical = api.Inputs(api.root_path(historical_root, "historical four-owner source"))
        self.source.successor._disjoint(self.root, self.historical.root)

        # Decline an unaccepted preparation before constructing or scanning the full acquisition.
        require(
            isinstance(expansion_sha, str) and len(expansion_sha) == 64,
            "select the completed expansion digest",
        )
        self.expansion_ref = {"path": self.source.APPLICATION, "sha256": expansion_sha}
        try:
            completed = self.inputs.ref(self.expansion_ref)
        except FileNotFoundError as exc:
            raise ValueError(
                "Missing completed original expansion at "
                + str(self.root / self.source.APPLICATION)
            ) from exc
        self.expansion_manifest = {"path": self.source.MANIFEST, "sha256": EXPANSION_MANIFEST_SHA}
        require(
            completed["state"] == "COMPLETE"
            and completed["capability"] == self.source.CAPABILITY
            and completed["root"] == str(self.root)
            and completed["manifest"] == self.expansion_manifest,
            "exact completed original expansion required",
        )
        # Only a completed original source may select its historical producer.
        # This qualification and the later correction use the current operator.
        self.source = publication._intake_implementation(self.root).source
        implementation = executing_module(self.source)
        prior = self.inputs.ref(self.expansion_manifest)
        self.proof = api.document(self.inputs.read(PROOF, PROOF_SHA))
        ledger = api.document(self.inputs.read(DECISIONS, DECISIONS_SHA))
        original = self.historical.ref(ORIGINAL_REQUEST)
        receipt = self.historical.ref(ORIGINAL_RECEIPT)
        original_manifest = self.historical.ref(receipt["manifest"])
        self.historical_identity = self.source.successor._identity(self.historical.root)
        api.git(
            self.historical.root,
            "merge-base",
            "--is-ancestor",
            original["identity"]["head"],
            self.historical_identity["head"],
        )
        require(
            original["identity"]["root"] == str(self.historical.root) == receipt["root"]
            and all(
                original["identity"][key] == self.historical_identity[key]
                for key in ("root", "repository", "origin")
            )
            and receipt["state"] == "COMPLETE"
            and not receipt["recovery_required"]
            and not receipt["release_approval_added"]
            and original_manifest["request"] == ORIGINAL_REQUEST
            and original["predecessor"]
            == original_manifest["predecessor"]
            == receipt["predecessor"]
            == prior["predecessor"],
            "four-owner source or immediate predecessor differs",
        )
        self.expanded = self.source.Acquisition(
            self.root, prior["source_drafts_root"], prior["archive_identity"]["root"]
        )
        reopened = self.source.reopen(self.expanded, expansion_sha)
        require(
            completed == reopened and self.expanded.predecessor is not None,
            "different expansion after native replay",
        )
        self.before = self.expanded.predecessor
        previous = self.before
        source = self.source.successor
        maintained = (*api.AGGREGATES, *source.LEDGERS, source.MARKER)
        previous_state = {p: api.sha(previous.maintained[p].content) for p in maintained}
        previous_state.update(source._optional_hashes(previous.publication))
        require(
            self.proof["source_qualification_granted"] is False
            and self.proof["four_owner_request"] == ORIGINAL_REQUEST
            and self.proof["four_owner_application"] == ORIGINAL_RECEIPT
            and self.proof["generation_prepared_sha256"] == EXPANSION_MANIFEST_SHA
            and self.proof["mapping_review_sha256"] == DECISIONS_SHA
            and self.proof["current_source_sha256"] == self.expanded.lineage["live_source_sha256"]
            and self.proof["prior_source_sha256"] == previous_state
            and self.proof["shared_predecessor_sha256"] == json_sha(self.expanded.prior)
            and self.proof["current_owner_inventory_sha256"]
            == self.source.transition.inventory_digest(self.expanded.owners)
            and self.proof["prior_owner_inventory_sha256"]
            == self.source.transition.inventory_digest(self.expanded.prior_owners)
            and self.proof["historical_review_refs_sha256"]
            == json_sha(self.expanded.prior["historical_reviews"])
            and self.proof["source_context_sha256"] == original["source_context"]["sha256"],
            "source-state evidence disagrees with its native endpoints",
        )
        canonical = source.PUBLICATION[0]
        self.final_holds = current_holds(
            self.inputs.read(canonical, self.proof["current_source_sha256"][canonical]),
            ledger,
            self.proof["owners"],
        )
        self.reviewers = set(self.expanded.scientists)
        acceptance = completed["acceptance"]
        review_name = acceptance["path"]
        previous_review = self.source.rr.parse_review_bundle(
            review_name,
            self.inputs.read(review_name, acceptance["sha256"]),
            self.inputs.read(
                str(Path(review_name).with_name("review.md")), acceptance["markdown_sha256"]
            ),
            self.root / "schema/record_review.yaml",
        )
        self.intake_finished = self.source.rr.timestamp(previous_review["finished_at"])
        self.operations = four_operations(
            original["operations"], self.proof["owners"], self.expanded.owners
        )
        self.context_ref = original["source_context"]
        require(
            self.historical.ref(self.context_ref) == self.before.source_context,
            "historical source context changed",
        )
        for op in self.operations.values():
            self.historical.read(op["proposal"]["path"], op["proposal"]["sha256"])
            inherited = self.before.inherited_holds(op["mim_id"])
            require(
                inherited is None or inherited == op["residual_holds"],
                "upstream residual holds differ",
            )
        selected = (
            api.document(self.inputs.read(MANIFEST))["qualification_producer"]
            if replay_operator
            else None
        )
        self.operator = OriginalOperator(
            self.source,
            publication._CAPTURE,
            implementation,
            selected,
        )
        self.check()

    def check(self):
        self.historical.verify()
        self.inputs.verify()
        self.expanded.check()
        self.operator.check()
        require(
            self.source.successor._identity(self.historical.root) == self.historical_identity,
            "historical four-owner Git checkout changed",
        )

    def verify_native(self):
        self.before.verify_native()
        self.check()

    def prepared(self):
        self.check()
        return {
            "schema_version": 1,
            "state": "PREPARED",
            "capability": CAPABILITY,
            "source_identity": self.expanded.identity,
            "expanded_application": self.expansion_ref,
            "expanded_manifest": self.expansion_manifest,
            "historical_four_root": str(self.historical.root),
            "historical_four_identity": self.historical_identity,
            "historical_four_request": ORIGINAL_REQUEST,
            "historical_four_receipt": ORIGINAL_RECEIPT,
            "historical_native_predecessor": self.expanded.prior,
            "source_state_proof": {"path": PROOF, "sha256": PROOF_SHA},
            "current_mapping_decisions": {"path": DECISIONS, "sha256": DECISIONS_SHA},
            "native_owners": len(self.expanded.owners),
            "owner_inventory_sha256": self.source.scope.CATALOG,
            "maintained_file_sha256": self.expanded.lineage["live_source_sha256"],
            "source_context": self.context_ref,
            "selected_owners": list(OWNERS),
            "current_canonical_obligations": self.final_holds,
            "qualification_producer": self.operator.reference,
            "authorized_only_after_acceptance": ACTION,
            "maintained_writes": [],
            "release_approval": False,
            "source_binding_edges": 0,
        }

    def acceptance(self, name, manifest_sha):
        api, successor = self.source.api, self.source.successor
        md = str(Path(name).with_name("review.md"))
        ref = {
            "path": name,
            "sha256": api.sha(self.inputs.read(name)),
            "markdown_sha256": api.sha(self.inputs.read(md)),
            "target_id": TARGET,
            "assessment_id": "disposition",
        }
        loaded = SimpleNamespace(
            inputs=self.inputs, root=self.root, head=self.expanded.identity["head"]
        )
        report, target, assessment, dims, inputs = successor._review(loaded, ref, scientific=False)
        required = {
            MANIFEST: manifest_sha,
            PROOF: PROOF_SHA,
            DECISIONS: DECISIONS_SHA,
            self.source.APPLICATION: self.expansion_ref["sha256"],
            self.source.MANIFEST: EXPANSION_MANIFEST_SHA,
        }
        reviewer = report["reviewer"]
        require(
            target == review_target(manifest_sha)
            and dims == LIMITS
            and len(report["targets"]) == 1
            and report["scope"]["coverage"] == "full"
            and all(inputs.get(k) == v for k, v in required.items())
            and all(f["status"] not in {"open", "deferred"} for f in report["findings"])
            and reviewer["independence"] == "independent"
            and reviewer.get("independence_basis")
            and reviewer["identity"] not in self.reviewers
            and self.intake_finished
            <= self.source.rr.timestamp(report["started_at"])
            <= self.source.rr.timestamp(report["finished_at"])
            <= self.source.rr.timestamp(self.source.rr.utc_now())
            and any(
                e["evidence_id"] in assessment["evidence_ids"]
                and e["reference"] == MANIFEST
                and e["support"] == "supports"
                and e.get("snapshot_sha256") == manifest_sha
                for e in report["evidence"]
            ),
            "separate independent source-predecessor assessment required",
        )
        return ref

    def complete(self, name):
        api = self.source.api
        raw = self.inputs.read(MANIFEST)
        require(raw == api.encoded(self.prepared()), "prepared source qualification differs")
        manifest = {"path": MANIFEST, "sha256": api.sha(raw)}
        acceptance = self.acceptance(name, manifest["sha256"])
        self.verify_native()
        return {
            "schema_version": 1,
            "state": "COMPLETE",
            "capability": CAPABILITY,
            "root": str(self.root),
            "manifest": manifest,
            "acceptance": acceptance,
            "authorized_action": ACTION,
            "maintained_writes": [],
            "release_approval": False,
            "source_binding_edges": 0,
        }

    def reopen(self, digest):
        with self.source.rr._directory(self.root, DIRECTORY) as directory:
            fcntl.flock(directory, fcntl.LOCK_SH)
            raw = self.inputs.read(APPLICATION, digest)
            selected = self.source.api.document(raw)
            expected = self.complete(selected["acceptance"]["path"])
            require(
                raw == self.source.api.encoded(expected), "completed source qualification differs"
            )
            self.check()
            return expected


class Predecessor:
    """Read and continuously guard the source side of a subsequent native correction."""

    def __init__(self, target, reference):
        api = publication.native()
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
        require(reference["kind"] == CAPABILITY, "unrecognized source predecessor")
        self.reference = copy.deepcopy(reference)
        self.target = api.root_path(target, "new source correction")
        self.root = api.root_path(reference["identity"]["root"], "qualified source")
        self.files = api.Inputs(self.root)
        require(
            reference["manifest"]["path"] == MANIFEST
            and reference["receipt"]["path"] == APPLICATION,
            "select the original qualification manifest and completed receipt",
        )
        self.manifest = self.files.ref(reference["manifest"])
        self.receipt = self.files.ref(reference["receipt"])
        require(
            self.manifest["source_identity"] == reference["identity"]
            and self.receipt["manifest"] == reference["manifest"]
            and self.receipt["state"] == "COMPLETE"
            and self.receipt["capability"] == CAPABILITY
            and self.receipt["root"] == str(self.root),
            "source qualification identity or receipt differs",
        )
        self.item = self._qualification()
        self.native = self.item.source.successor
        require(
            self.item.expanded.identity == reference["identity"],
            "qualified source checkout changed",
        )
        for external in (
            self.root,
            self.item.historical.root,
            self.item.expanded.originals.root,
            self.item.before.root,
        ):
            self.native._disjoint(self.target, external)
        api.git(
            self.target,
            "merge-base",
            "--is-ancestor",
            self.item.expanded.identity["head"],
            self.native._identity(self.target)["head"],
        )
        self.native._ancestry(self.target, self.item.expanded.prior)
        require(
            self.item.reopen(reference["receipt"]["sha256"]) == self.receipt,
            "source qualification reread differs",
        )
        self.history = self.item.before.history
        require(
            reference["historical_reviews"] == [spec for spec, _, _ in self.history],
            "qualified review obligations differ",
        )
        self.source_context = self.item.before.source_context
        self.owners = api.inventory(self.root)
        require(
            api.hashes(self.owners) == self.item.expanded.owners, "qualified source owners differ"
        )
        self.maintained = {
            **self.owners,
            **{
                name: self.item.source.FrozenFile.capture(self.root / name)
                for name in (*api.AGGREGATES, *self.native.LEDGERS, self.native.MARKER)
            },
        }
        self.marker = self.maintained[self.native.MARKER]
        self.publication = self.native._optional(self.root, self.native.PUBLICATION)
        self.parents = self.native._parents(self.root, self.native.PUBLICATION)
        live = self.item.expanded.lineage["live_source_sha256"]
        require(
            self.native._optional_hashes(self.publication)
            == reference["publication_beforeimages"]
            == {name: live[name] for name in self.native.PUBLICATION}
            and all(
                api.sha(self.maintained[name].content) == live[name]
                for name in (*api.AGGREGATES, *self.native.LEDGERS, self.native.MARKER)
            ),
            "qualified maintained inputs or publication presences differ",
        )
        self.check()

    def _qualification(self):
        return Qualification(
            self.root,
            self.manifest["historical_four_root"],
            self.manifest["expanded_application"]["sha256"],
            replay_operator=True,
        )

    def bind_operations(self, operations):
        current = four_operations(operations, self.item.proof["owners"], self.item.expanded.owners)
        require(
            all(
                current[mid]["residual_holds"] == self.item.operations[mid]["residual_holds"]
                and current[mid]["rejected_identifiers"]
                == self.item.operations[mid]["rejected_identifiers"]
                and current[mid]["rejected_labels"] == self.item.operations[mid]["rejected_labels"]
                for mid in OWNERS
            ),
            "new source request changes original residual holds or rejection scope",
        )

    def inherited_holds(self, mid):
        require(mid in self.item.operations, "owner outside the qualified four-owner scope")
        return self.item.operations[mid]["residual_holds"]

    def check(self):
        self.item.check()
        self.files.verify()
        self.native._optional_check(self.root, self.publication)
        self.native._check_parents(self.parents)
        for f in self.maintained.values():
            f.verify()

    def verify_native(self):
        self.item.verify_native()
        self.check()

    def closure(self):
        api = self.item.source.api
        groups = copy.deepcopy(self.item.before.closure())
        for inputs in (
            self.files,
            self.item.inputs,
            self.item.expanded.inputs,
            self.item.expanded.originals,
            self.item.expanded.archive,
            self.item.expanded.scope_guard.inputs,
            self.item.historical,
            self.item.operator.inputs,
        ):
            group = groups.setdefault(str(inputs.root), {})
            for name, frozen in inputs.files.items():
                pin = api.sha(frozen.content)
                require(name not in group or group[name] == pin, "conflicting qualified evidence")
                group[name] = pin
        groups.setdefault(str(self.root), {}).update(api.hashes(self.maintained))
        groups[str(self.root)].update(self.native._optional_hashes(self.publication))
        self.check()
        return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["inspect", "prepare", "apply", "verify"])
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--historical-four-root", type=Path, required=True)
    parser.add_argument("--expansion-sha256", required=True)
    parser.add_argument("--acceptance")
    parser.add_argument("--sha256")
    args = parser.parse_args()
    item = Qualification(
        args.root,
        args.historical_four_root,
        args.expansion_sha256,
        replay_operator=args.operation in {"apply", "verify"},
    )
    if args.operation == "inspect":
        manifest = item.prepared()
        print(
            item.source.api.encoded(
                {
                    "manifest": manifest,
                    "review_target": review_target(
                        item.source.api.sha(item.source.api.encoded(manifest))
                    ),
                    "review_dimensions": LIMITS,
                }
            ).decode()
        )
        return
    if args.operation == "verify":
        require(args.sha256, "select the exact completed source qualification")
        print(item.reopen(args.sha256)["state"], args.sha256)
        return
    if args.operation == "apply":
        require(args.acceptance, "select an independent current review")
        value, path = item.complete(args.acceptance), APPLICATION
    else:
        value, path = item.prepared(), MANIFEST
    raw = item.source.api.encoded(value)
    item.source.immutable_source_evidence.store(
        item.root, DIRECTORY, path, raw, item.check, item.source.rr
    )
    print(value["state"], item.source.api.sha(raw))


if __name__ == "__main__":
    from mediaingredientmech.curate.qualified_correction import implementation

    _, correction = implementation()
    correction.qualification_main()
