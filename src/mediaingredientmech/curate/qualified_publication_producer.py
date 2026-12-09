"""Capture the December corrected-source counterpart to the native stable SSSOM publisher."""

import inspect
import types
from functools import wraps
from pathlib import Path
from typing import Any

DIRECTORY = "src/mediaingredientmech/curate/"
LOADER = DIRECTORY + "qualified_publication_producer.py"
CLI = DIRECTORY + "qualified_publication.py"
BASE = DIRECTORY + "adoption_producer.py"
PUBLISHER = DIRECTORY + "stable_publication_producer.py"
CORRECTION = DIRECTORY + "qualified_correction_producer.py"
GUIDE = "docs/QUALIFIED_SSSOM_PUBLICATION.md"
QUALIFICATION = "december-four-owner-source-predecessor-v1"
HANDOFF = "native-qualified-four-owner-publication-handoff-v1"


def _module(root, relative):
    path = root / relative
    raw = path.read_bytes()
    module = types.ModuleType("_qualified_publication_" + path.stem)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module, raw


def correction_steps(publication, endpoint, ordinary_steps):
    """Join the authenticated older corrections, intake, and current correction in order."""
    api, require = publication.native(), publication.require
    loaded = endpoint.loaded
    predecessor = loaded.predecessor
    require(predecessor.reference["kind"] == QUALIFICATION, "wrong four-owner predecessor")
    item = predecessor.item
    intake = item.expanded
    require(item.before is intake.predecessor, "different native intake predecessor")
    original = ordinary_steps(item.before.endpoint)
    before = endpoint.manifest["before_inventory"]
    after = endpoint.manifest["after_inventory"]
    require(
        bool(original)
        and original[-1]["after"] == intake.prior_owners
        and api.hashes(predecessor.owners) == intake.owners == before == api.hashes(loaded.owners)
        and after == loaded.after_inventory,
        "four-owner source inventory continuity differs",
    )
    # A grouped file closure describes captures; only the reconstructed native objects
    # name actual source operations. The intake interval adds no corrective operation.
    roots = [Path(step["root"]) for step in original]
    require(
        len(roots) + 2 <= predecessor.native.MAX_SUCCESSOR_ANCESTRY + 1,
        "qualified CAS ancestry limit exceeded",
    )
    for root in (predecessor.root, endpoint.root):
        for prior in roots:
            predecessor.native._disjoint(prior, root)
        roots.append(root)
    operations = loaded.request["operations"]
    predecessor.bind_operations(operations)
    changed = {op["after_path"]: op["proposal"]["sha256"] for op in operations}
    protected = intake.lineage["protected_cas_owner_sha256"]
    require(
        len(changed) == 4
        and len(protected) == 7
        and changed.keys().isdisjoint(protected)
        and all(intake.prior_owners.get(p) == before.get(p) == pin for p, pin in protected.items())
        and all(path in before and before[path] != pin for path, pin in changed.items())
        and after == {**before, **changed},
        "protected CAS owner or exact four-owner postimages differ",
    )
    return [
        *original,
        {
            "root": str(predecessor.root),
            "operations": [],
            "before": intake.prior_owners,
            "after": intake.owners,
            "selected_before": {},
        },
        {
            "root": str(endpoint.root),
            "operations": operations,
            "before": before,
            "after": after,
            "selected_before": {
                op["mim_id"]: loaded.owners[op["before"]["path"]].content for op in operations
            },
        },
    ]


def _identifier(token):
    prefix, separator, local = token.strip().partition(":")
    return (prefix.casefold(), local) if separator else ("", prefix)


def bind_holds(publication, selection, obligations, operations):
    """Keep each previously held canonical row in the complete native selection history."""
    require = publication.require
    prior = {}
    for entry in selection["rows"]:
        for before in entry["before_rows"]:
            position = before["position"]
            require(position not in prior, "duplicate prior canonical row in selection")
            prior[position] = (entry, before["row"])
    for owner, holds in obligations.items():
        for held in holds:
            require(held["position"] in prior, "qualified canonical obligation missing")
            entry, row = prior[held["position"]]
            require(
                publication.native().digest(row) == held["row_sha256"]
                and held["disposition"] == "WITHHOLD"
                and (row["subject_id"], row["predicate_id"], row["object_id"])
                == (owner, held["predicate"], held["object_id"]),
                "qualified canonical obligation differs",
            )
            action = "INSTALL_WITHHOLD" if entry["candidate_position"] else "REMOVE_WITH_HISTORY"
            require(entry.get("mandatory_disposition", action) == action, "conflicting row holds")
            entry["mandatory_disposition"] = action
            entry["qualified_source_obligation"] = held
    rejected = {
        operation["mim_id"]: {
            _identifier(token): token for token in operation["rejected_identifiers"]
        }
        for operation in operations
    }
    for entry in selection["rows"]:
        row = entry["candidate_row"]
        if row is None or not (owner_rejections := rejected.get(row["subject_id"])):
            continue
        exposures: dict[str, set[str]] = {}
        for surface, tokens in (
            ("object_id", [row["object_id"]] if row["predicate_id"] == "skos:exactMatch" else []),
            ("other", entry["proposed_row"].get("other", "").split("|")),
        ):
            for token in tokens:
                if original := owner_rejections.get(_identifier(token)):
                    exposures.setdefault(original, set()).add(surface)
        if exposures:
            require(
                entry.get("mandatory_disposition", "INSTALL_WITHHOLD") == "INSTALL_WITHHOLD",
                "conflicting source identifier dispositions",
            )
            entry["mandatory_disposition"] = "INSTALL_WITHHOLD"
            entry["rejected_source_identifiers"] = {
                token: sorted(surfaces) for token, surfaces in sorted(exposures.items())
            }
    return selection


def check_claims(publication, manifest, endpoint, reference):
    publication.require(endpoint is not None, "completed qualified correction required")
    claims = publication._cas_source_claims(manifest, reference)
    publication.require(claims is not None, "current seven-case CAS dispositions required")
    protected = endpoint.loaded.predecessor.item.expanded.lineage["protected_cas_owner_sha256"]
    entries = claims["entries"]
    publication.require(
        claims["source_correction"] == reference
        and len(entries) == len(protected) == 7
        and {entry["owner"]["path"]: entry["owner"]["sha256"] for entry in entries} == protected
        and sum(entry["action"] == "RETIRE_INVALID_CAS" for entry in entries) == 2,
        "current CAS dispositions must cover all seven protected owners and both withdrawals",
    )
    publication._cas_source_withdrawals(claims, publication._cas_correction_steps(endpoint))


def load(root, loader_bytes):
    """Use separate private captures so earlier source and publication receipts retain their closure."""
    pub_loader, pub_raw = _module(root, PUBLISHER)
    ordinary, _ = pub_loader.load(root, pub_raw)
    source_loader, source_raw = _module(root, CORRECTION)
    source_capture, correction = source_loader.load(root, source_raw)
    helper, helper_raw = _module(root, BASE)
    helper.ENTRY, helper.LOADER = pub_loader.ENTRY, LOADER
    helper.MODULES = tuple(ordinary.sources)
    helper.SCRIPTS = (*source_capture.files, CLI, GUIDE)
    capture, pub = helper.load(root, loader_bytes)
    pub.require(
        capture.files[BASE][0] == helper_raw
        and all(capture.files[k][0] == f[0] for k, f in source_capture.files.items())
        and all(capture.files[k][0] == f[0] for k, f in ordinary.files.items()),
        "qualified publication and source captures disagree",
    )
    source_pins = {k: pub.native().sha(f[0]) for k, f in source_capture.files.items()}
    legacy_steps, legacy_selection = pub._cas_correction_steps, pub._selection
    native_generate = pub.generate
    generation_signature = inspect.signature(native_generate)
    legacy_guard: Any = pub._SourcePublicationGuard

    def select(root, reference, files, *, before=None, publication_receipt=None, generation=False):
        value = pub.native().document(pub._read_ref(files, reference))
        pub.require(
            value.get("capability") == correction.CAPABILITY
            and value.get("producer", {}).get("files") == source_pins
            and value["producer"].get("runtime") == source_capture.runtime,
            "select the completed qualified correction and its exact source producer",
        )
        source_capture.verify()
        return correction.Endpoint(
            root,
            value,
            publication=before if publication_receipt is not None else None,
            publication_receipt=publication_receipt,
        )

    class Guard(legacy_guard):
        def _implementation(self):
            super()._implementation()
            pub.require(
                self.capture is source_capture and self.producer["files"] == source_pins,
                "unsupported qualified source handoff producer",
            )

        def proof(self):
            return {
                **super().proof(),
                "capability": HANDOFF,
                "qualification": self.source.predecessor.reference["receipt"],
            }

    pub._successor = select
    pub._SourcePublicationGuard = Guard
    pub._cas_correction_steps = lambda endpoint: correction_steps(pub, endpoint, legacy_steps)
    pub._cas_source_correction = lambda manifest, endpoint, ref: check_claims(
        pub, manifest, endpoint, ref
    )

    @wraps(native_generate)
    def generate(*args, **kwargs):
        inputs = generation_signature.bind(*args, **kwargs).arguments
        pub.require(
            all(
                inputs.get(name)
                for name in (
                    "curation_successor",
                    "curation_successor_sha256",
                    "cas_dispositions",
                    "cas_dispositions_sha256",
                )
            )
            and inputs["adoption_stage"] is None
            and inputs["adoption_receipt"] is None,
            "select the qualified source and current CAS dispositions with both digests",
        )
        return native_generate(*args, **kwargs)

    def selection(loaded):
        pub.require(loaded.successor is not None, "completed qualified correction required")
        source = loaded.successor.loaded
        return bind_holds(
            pub,
            legacy_selection(loaded),
            source.predecessor.item.final_holds,
            source.request["operations"],
        )

    pub.generate = generate
    pub._selection = selection
    capture.verify()
    return capture, pub
