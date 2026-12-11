"""Prepare, accept and reopen a current catalog-membership decision (#1734).

This finite acquisition performs one prospective source-scope adoption. Its only
write is a new evidence product. The original component edit, native owner bytes,
SSSOM decisions, and source-correction marker remain historical facts.
"""

import argparse
import copy
import fcntl
import os
import secrets
from pathlib import Path
from types import SimpleNamespace

from mediaingredientmech.curate import curation_successor as successor
from mediaingredientmech.curate.publication_guard import FrozenFile
from mediaingredientmech.validation import intake_source_transition as transition
from mediaingredientmech.validation.component_partonomy import validate_component_partonomy

api = successor.native()
rr = successor._CAPTURE.script("scripts/record_review.py")
CAPABILITY = "prospective-native-component-catalog-scope-v1"
HEAD = "783620bbf7b891aca8e849891b40f255c98f6e98"
FIX = "104eccc1518277a005736b16909e078937cb1872"
OLD = "ebd3fea0f08f3caec76a8573bd8a63af2d3b8350"
OWNER = "data/ingredients/mapped/CyclopentanolCO2.yaml"
PART = "data/ingredients/mapped/Cyclopentanol.yaml"
MIM = "MIM:0000794"
PART_MIM = "MIM:0003370"
CHEMICAL = "CHEBI:16133"
CATALOG = "ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b"
SCOPE = "components[component_id=CHEBI:16133].reference_scope"
REVIEW = "reports/successor_sssom_20261208/mapping-review.json"
ROWS = "reports/successor_sssom_20261208/evidence/rows-008.json"
OBSERVATION = "reports/original_cyclopentanol_scope_20261209/observation.json"
OBSERVATION_SHA = "da2b13a9ce2ceecb6d2ce22e1a63d688aebcbd65909a67129b86727e84724a01"
DIRECTORY = "reports/prospective_component_scope_20261209"
PAYLOAD = DIRECTORY + "/payload.json"
MANIFEST = DIRECTORY + "/prepared-v2.json"
APPLICATION = DIRECTORY + "/application-v2.json"
CHECKS = (
    "MAPPING_SEMANTICS.md",
    "src/mediaingredientmech/validation/component_partonomy.py",
    "scripts/record_review.py",
    "schema/record_review.yaml",
    "reports/defined_substrate_intake_20261208/README.md",
)
SCOPE_ACTION = "adopt_present_component_catalog_scope"
APPLY_ACTION = "accept_prepared_present_scope_only"
DESCRIPTION = "Exact prospective catalog-scope decision and retained source obligations"
TECH_DESCRIPTION = "Exact prepared prospective catalog-scope manifest bytes"


def require(condition, message):
    if not condition:
        raise ValueError("Prospective component scope: " + message)


def scope_delta(before, current, part):
    proposed = copy.deepcopy(before)
    selected = [c for c in proposed["components"] if c.get("component_id") == CHEMICAL]
    require(
        before["mim_id"] == current["mim_id"] == MIM
        and len(selected) == 1
        and selected[0]["component_name"] == "cyclopentanol"
        and selected[0]["reference_scope"] == "EXTERNAL_TERM",
        "unexpected prior owner or component",
    )
    selected[0]["reference_scope"] = "MIM_CATALOG"
    require(proposed == current, "another source field changed")
    require(
        part["mim_id"] == PART_MIM
        and part["mapping_status"] == "MAPPED"
        and part["identifier"] == part["ontology_mapping"]["ontology_id"] == CHEMICAL,
        "no active standalone owner for the component",
    )


def hold(review, evidence, before, current):
    selected = [r for r in review["decisions"] if r["source_position"] == 868]
    require(len(selected) == 1, "duplicate or absent held row")
    decision, original = selected[0], evidence["entries"]["868"]
    require(
        decision["disposition"]
        == original["december_disposition"]
        == original["disposition"]
        == "WITHHOLD"
        and decision["owner_record"] == original["owner_record"] == OWNER
        and decision["review_evidence"] == ROWS
        and decision["evidence_key"] == "868"
        and decision["row_sha256"] == original["row_sha256"]
        and decision["review_reason"] == original["review_reason"]
        and original["december_owner_sha256"] == before
        and original["owner_record_sha256"] == current,
        "held mapping obligation changed",
    )
    return dict(decision, original_owner_sha256=before, current_owner_sha256=current)


def _tracked(root, revision, name):
    mode = api.git(root, "ls-tree", "--format=%(objectmode)", revision, "--", name).strip()
    require(mode == b"100644", "nonregular or absent Git input: " + name)
    return api.git(root, "cat-file", "blob", revision + ":" + name)


class Acquisition:
    def __init__(self, root):
        self.root = api.root_path(root, "current catalog scope")
        self.identity = successor._identity(self.root)
        require(self.identity["head"] == HEAD, "different acquisition")
        self.inputs = api.Inputs(self.root)
        self.loaded = SimpleNamespace(root=self.root, head=HEAD, inputs=self.inputs)
        self.implementation = [
            FrozenFile.capture(p)
            for p in (
                Path(__file__),
                Path(transition.__file__),
                Path(validate_component_partonomy.__code__.co_filename),
            )
        ]
        require(
            api.git(self.root, "rev-parse", FIX + "^").decode().strip() == OLD,
            "historical component predecessor changed",
        )
        for name in (
            OWNER,
            PART,
            *api.AGGREGATES,
            *successor.LEDGERS,
            successor.MARKER,
            REVIEW,
            ROWS,
            *CHECKS,
        ):
            require(
                self.inputs.read(name) == _tracked(self.root, HEAD, name),
                "changed acquisition input: " + name,
            )
        before = _tracked(self.root, OLD, OWNER)
        raw = self.inputs.read(OWNER)
        require(raw == _tracked(self.root, FIX, OWNER), "historical postimage differs")
        historical, current, part = map(
            transition.load_record, (before, raw, self.inputs.read(PART))
        )
        scope_delta(historical, current, part)
        observation = api.document(self.inputs.read(OBSERVATION, OBSERVATION_SHA))
        require(
            observation["historical_assessed_owner_edit_application"] is None
            and observation["original_change"]["postimage_sha256"] == api.sha(raw)
            and observation["original_change"]["preimage_sha256"] == api.sha(before),
            "original observation differs from genuine Git inputs",
        )
        decisions = hold(
            api.document(self.inputs.read(REVIEW)),
            api.document(self.inputs.read(ROWS)),
            api.sha(before),
            api.sha(raw),
        )
        records = [
            r
            for name in api.AGGREGATES
            for r in transition.load_record(self.inputs.read(name))["ingredients"]
        ]
        require(
            len(records) == 9980
            and all(
                [r for r in records if r["mim_id"] == owner["mim_id"]] == [owner]
                for owner in (current, part)
            )
            and not validate_component_partonomy(records),
            "current aggregate, source owner, or catalog partonomy differs",
        )
        stale = validate_component_partonomy(
            [historical if r["mim_id"] == MIM else r for r in records]
        )
        require(
            len(stale) == 1
            and stale[0].code == "STALE_EXTERNAL_SCOPE"
            and stale[0].record_id == current["identifier"],
            "unexpected counterfactual component result",
        )
        self.scientific_inputs = api.hashes(self.inputs.files)
        self.publication = {}
        for name in successor.PUBLICATION:
            if api.git(self.root, "ls-tree", HEAD, "--", name).strip():
                raw_publication = self.inputs.read(name)
                require(
                    raw_publication == _tracked(self.root, HEAD, name),
                    "changed publication beforeimage",
                )
                self.publication[name] = api.sha(raw_publication)
            else:
                self.publication[name] = None
        self.review_times = {}
        self.payload = {
            "capability": CAPABILITY,
            "revision": HEAD,
            "action": SCOPE_ACTION,
            "owner": MIM,
            "owner_path": OWNER,
            "selector": SCOPE,
            "current_scope": "MIM_CATALOG",
            "component_id": CHEMICAL,
            "referenced_owner": PART_MIM,
            "referenced_path": PART,
            "historical_delta": {
                "predecessor": OLD,
                "revision": FIX,
                "before_sha256": api.sha(before),
                "after_sha256": api.sha(raw),
                "prior_scope": "EXTERNAL_TERM",
            },
            "original_assessed_application": None,
            "approval_effective": "present_only",
            "held_mapping": decisions,
            "source_inputs": self.scientific_inputs,
            "catalog_inventory_sha256": CATALOG,
            "catalog_owners": len(records),
            "maintained_writes": [],
            "release_approval": False,
            "whole_intake_admission": False,
        }

    def check(self):
        self.inputs.verify()
        require(
            all(
                not os.path.lexists(self.root / p)
                for p, pin in self.publication.items()
                if pin is None
            ),
            "an originally absent publication product appeared",
        )
        require(
            successor._identity(self.root) == self.identity, "live acquisition identity changed"
        )
        require(
            transition.inventory_digest(api.hashes(api.inventory(self.root))) == CATALOG,
            "complete live owner complement changed",
        )
        successor._CAPTURE.verify()
        for source in self.implementation:
            source.verify()

    def saved(self, name, expected):
        require(self.inputs.read(name) == api.encoded(expected), "stored product differs: " + name)

    def reference(self, name, technical):
        path = Path(name)
        raw = self.inputs.read(name)
        md = str(path.with_name("review.md"))
        return {
            "path": name,
            "sha256": api.sha(raw),
            "markdown_sha256": api.sha(self.inputs.read(md)),
            "target_id": "prepared-scope" if technical else "current-catalog-scope",
            "assessment_id": "disposition",
        }

    def review(self, name, technical=False):
        reference = self.reference(name, technical)
        report, target, assessment, dims, inputs = successor._review(
            self.loaded, reference, scientific=not technical
        )
        prepared = self.inputs.read(MANIFEST) if technical else None
        path = MANIFEST if technical else PAYLOAD
        selector = "prepared" if technical else MIM
        required = {**self.scientific_inputs, PAYLOAD: api.sha(self.inputs.read(PAYLOAD))}
        if technical:
            required.update(self.science_union)
            required.update({p: pin for p, pin in self.publication.items() if pin is not None})
            required[MANIFEST] = api.sha(prepared)
        require(
            all(inputs.get(p) == pin for p, pin in required.items()),
            "review omits exact evidence inputs",
        )
        require(target == self.target(technical), "review target differs")
        require(
            len(report["targets"]) == 1
            and report["scope"]["coverage"] == "full"
            and not any(f["status"] in {"open", "deferred"} for f in report["findings"]),
            "incomplete scope or unresolved finding",
        )
        expected = {
            "action": APPLY_ACTION if technical else SCOPE_ACTION,
            "owner": MIM,
            "selection": selector,
            "held_mapping": "868:WITHHOLD",
            "original_assessed_application": "absent",
            "effective": "present_only",
        }
        require(
            dims == expected, "review disposition lacks exact authority or retained obligations"
        )
        selected = {e["evidence_id"]: e for e in report["evidence"]}
        require(
            any(
                selected[i]["support"] == "supports"
                and selected[i]["reference"] == path
                and selected[i].get("snapshot_sha256") == inputs[path]
                for i in assessment["evidence_ids"]
            ),
            "assessment omits exact selected evidence",
        )
        self.review_times[name] = rr.timestamp(report["finished_at"])
        require(
            self.review_times[name] <= rr.timestamp(rr.utc_now()),
            "future review cannot authorize action",
        )
        return reference, report["reviewer"], inputs

    def target(self, technical):
        path = MANIFEST if technical else PAYLOAD
        return {
            "target_id": "prepared-scope" if technical else "current-catalog-scope",
            "kind": "snapshot_row",
            "label": (
                "Prepared prospective source-scope adoption"
                if technical
                else "Prospective component catalog scope"
            ),
            "path": path,
            "selector": "prepared" if technical else MIM,
            "semantic_digest": {
                "algorithm": "sha256" if technical else "sha256-canonical-json-v1",
                "sha256": (
                    api.sha(self.inputs.read(path)) if technical else api.digest(self.payload)
                ),
                "description": TECH_DESCRIPTION if technical else DESCRIPTION,
            },
            "owner_paths": [
                {
                    "repository": successor.REPOSITORY,
                    "path": path,
                    "role": "prospective source scope",
                }
            ],
        }

    def prepare(self, primary, skeptic):
        self.saved(PAYLOAD, self.payload)
        scientists, refs, self.science_union = [], [], {}
        for name in (primary, skeptic):
            ref, reviewer, inputs = self.review(name)
            refs.append(ref)
            scientists.append(reviewer["identity"])
            self.science_union.update(inputs)
            self.science_union[name] = ref["sha256"]
            self.science_union[str(Path(name).with_name("review.md"))] = ref["markdown_sha256"]
        require(
            primary != skeptic
            and len(set(scientists)) == 2
            and reviewer["independence"] == "independent"
            and reviewer.get("independence_basis"),
            "separate independent skeptical reviewer required",
        )
        self.scientists = scientists
        return {
            "state": "PREPARED",
            "capability": CAPABILITY,
            "acquisition": self.identity,
            "producer": {
                "implementation": {f.path.name: api.sha(f.content) for f in self.implementation},
                "native_files": {p: api.sha(v[0]) for p, v in successor._CAPTURE.files.items()},
                "runtime": successor._CAPTURE.runtime,
            },
            "payload_sha256": api.sha(self.inputs.read(PAYLOAD)),
            "publication_beforeimages": self.publication,
            "primary": refs[0],
            "skeptic": refs[1],
            "historical_application_authority": None,
            "effect": SCOPE_ACTION,
            "maintained_writes": [],
            "whole_intake_admission": False,
        }

    def complete(self, primary, skeptic, acceptance, applied_at):
        manifest = self.prepare(primary, skeptic)
        self.saved(MANIFEST, manifest)
        ref, reviewer, _ = self.review(acceptance, technical=True)
        require(
            reviewer["identity"] not in self.scientists
            and reviewer["independence"] == "independent"
            and reviewer.get("independence_basis")
            and acceptance not in {primary, skeptic},
            "separate independent prepared-manifest acceptance required",
        )
        require(
            max(self.review_times[primary], self.review_times[skeptic])
            <= self.review_times[acceptance]
            <= rr.timestamp(applied_at)
            <= rr.timestamp(rr.utc_now()),
            "invalid prospective decision chronology",
        )
        return {
            "state": "COMPLETE",
            "capability": CAPABILITY,
            "acquisition": self.identity,
            "manifest": {"path": MANIFEST, "sha256": api.sha(self.inputs.read(MANIFEST))},
            "acceptance": ref,
            "authorized_effect": SCOPE_ACTION,
            "applied_at": applied_at,
            "historical_application_authority": None,
            "whole_intake_admission": False,
            "release_approval": False,
            "maintained_writes": [],
        }


def store(acquisition, name, value):
    """Install an immutable artifact atomically after a complete live source recheck."""
    raw = api.encoded(value)
    leaf = Path(name).name
    with rr._directory(acquisition.root, DIRECTORY, create=True) as folder:
        # A retry must not return success for another writer's link while that
        # writer can still roll it back after its terminal source check.
        fcntl.flock(folder, fcntl.LOCK_EX)
        temporary = ".stage-" + secrets.token_hex(12)
        rr._write_new(folder, temporary, raw)
        owned = os.open(temporary, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=folder)
        installed = False
        try:
            try:
                acquisition.check()
                try:
                    os.link(
                        temporary, leaf, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False
                    )
                    installed = True
                except FileExistsError:
                    pass  # Only complete exact prior bytes may be reused.
            finally:
                os.unlink(temporary, dir_fd=folder)
            os.fsync(folder)
            acquisition.saved(name, value)
            acquisition.check()
        except BaseException:
            # The final persisted-file or live-source check can still fail. Keep
            # the original inode open and remove only this invocation's new link.
            if installed:
                try:
                    found = os.stat(leaf, dir_fd=folder, follow_symlinks=False)
                    if os.path.samestat(found, os.fstat(owned)):
                        os.unlink(leaf, dir_fd=folder)
                        os.fsync(folder)
                except FileNotFoundError:
                    pass
            raise
        finally:
            os.close(owned)


def verify(root, expected_sha):
    """Reopen and reconstruct the genuinely accepted current component scope."""
    a = Acquisition(root)
    with rr._directory(a.root, DIRECTORY) as folder:
        fcntl.flock(folder, fcntl.LOCK_SH)
        application = api.document(a.inputs.read(APPLICATION, expected_sha))
        prepared = a.inputs.ref(application["manifest"])
        actual = a.complete(
            prepared["primary"]["path"],
            prepared["skeptic"]["path"],
            application["acceptance"]["path"],
            application["applied_at"],
        )
        a.saved(APPLICATION, actual)
        a.check()
    return actual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["inspect", "prepare", "apply", "verify"])
    parser.add_argument("--root", required=True, type=Path)
    for field in ("primary", "skeptic", "acceptance", "application-sha256"):
        parser.add_argument("--" + field)
    args = parser.parse_args()
    if args.operation == "verify":
        require(bool(args.application_sha256), "select the exact application digest")
        result = verify(args.root, args.application_sha256)
        print(result["state"], args.application_sha256)
        return
    a = Acquisition(args.root)
    if args.operation == "inspect":
        name, value = PAYLOAD, a.payload
    elif args.operation == "prepare":
        require(args.primary and args.skeptic, "two actual scientific reviews required")
        name, value = MANIFEST, a.prepare(args.primary, args.skeptic)
    else:
        require(
            args.primary and args.skeptic and args.acceptance,
            "a prepared manifest and independent acceptance required",
        )
        applied_at = (
            api.document(a.inputs.read(APPLICATION))["applied_at"]
            if os.path.lexists(a.root / APPLICATION)
            else rr.utc_now()
        )
        name, value = (
            APPLICATION,
            a.complete(args.primary, args.skeptic, args.acceptance, applied_at),
        )
    store(a, name, value)
    print(name, api.sha(a.inputs.read(name)))


if __name__ == "__main__":
    main()
