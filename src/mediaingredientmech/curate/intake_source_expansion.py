"""Prepare and accept the December source inventory for generation, MIM #1734.

The source-only intake transactions, prospective component scope and historical
CAS source corrections retain separate authority. No mapping or owner is written.
"""

import argparse
import fcntl
import os
from pathlib import Path
from types import SimpleNamespace

from mediaingredientmech.curate import prospective_component_scope as scope
from mediaingredientmech.curate.apply_receipt import reserve_receipt_outputs
from mediaingredientmech.curate.publication_guard import FrozenFile, finish_receipt
from mediaingredientmech.validation import intake_source_transition as transition

successor, api, rr = scope.successor, scope.api, scope.rr
CAPABILITY = "reviewed-source-inventory-for-generation-v1"
DIRECTORY = "reports/native_expanded_intake_20261209"
MANIFEST = DIRECTORY + "/prepared.json"
APPLICATION = DIRECTORY + "/application.json"
SELECTOR = DIRECTORY + "/original-applications.json"
SELECTOR_SHA = "335b93d30ad7b6cfae64044aa1ca81bcc8a03b3db339698856e775b53976236a"
TRANSITION = "reports/successor_owner_intake_continuity_20261209/verified-intake-transition.json"
TRANSITION_SHA = "b414b26d084da1cf9894232ff4d773e65a4f4050653dfd30dd9b59ab5a91bf7b"
SCOPE_SHA = "d869e15fe53e5a1a8ea165c56672e497dfc0e4161c7583e3128ae0e5d3c095f6"
ARCHIVE_ENDPOINT = ".temp/full-source-successor-endpoint-v1/ENDPOINT.json"
ACTION = "accept_current_generation_source_inventory_only"
BASE = "1118cc679d1f5ccb292f2fa1a91e24c58f70ad01"
TARGET_ID = "prepared-intake-source"
DIMS = {
    "action": ACTION,
    "role": "generation_input",
    "source_binding": "none",
    "release_authority": "none",
    "historical_component_authority": "absent",
}


def require(value, reason):
    if not value:
        raise ValueError("Intake source expansion: " + reason)


def compare_original(root, originals, selected, evidence):
    """Read the two original physical receipts and every claimed Git postimage."""
    rev = selected["revision"]
    applied = originals.ref(selected["application"])
    dry = originals.ref(selected["authorized_dry_run"])
    require(
        dry["state"] == "dry_run_only"
        and applied["state"] == "dependent_native_draft"
        and dict(applied, state=dry["state"]) == dry,
        "original dry-run/application pair differs",
    )
    parent = api.git(root, "rev-parse", rev + "^1").decode().strip()
    require(
        parent
        == selected["first_parent"]
        == applied.get("baseline", applied.get("dependent_mim_head"))
        and applied["source_binding_edges"] == 0
        and applied.get("new_public_release_assertions", 0) == 0,
        "original source draft selected a different scope or baseline",
    )
    pins = api.baseline_inventory(root, rev)
    require(
        transition.inventory_digest(pins) == evidence["owner_inventory_sha256"],
        "intermediate owner population differs",
    )
    declared = applied["draft_sha256"]
    for path, pin in declared.items():
        if path in pins:
            require(pins[path] == pin, "original owner write differs: " + path)
        else:
            require(
                path in {*api.AGGREGATES, *successor.LEDGERS[:1], successor.PUBLICATION[0]}
                and api.sha(scope._tracked(root, rev, path)) == pin,
                "original nonowner write differs: " + path,
            )
    names = [
        "data/ingredients",
        *api.AGGREGATES,
        *successor.LEDGERS,
        successor.MARKER,
        successor.PUBLICATION[0],
    ]
    changed = set(
        api.git(root, "diff", "--no-renames", "--name-only", "-z", parent, rev, "--", *names)
        .decode()
        .split("\0")
    ) - {""}
    require(
        changed <= declared.keys()
        and len(declared) == selected["declared_outputs"]
        and sum(p.startswith("data/ingredients/") for p in changed)
        == selected["changed_owner_paths"]
        == evidence["changed_owner_postimages"],
        "unexplained source or publication change",
    )


class Acquisition:
    def __init__(self, root, originals, archive):
        self.root = api.root_path(root, "current intake")
        self.originals = api.Inputs(api.root_path(originals, "original source drafts"))
        self.archive = api.Inputs(api.root_path(archive, "completed source predecessor"))
        for left, right in (
            (self.root, self.archive.root),
            (self.root, self.originals.root),
            (self.archive.root, self.originals.root),
        ):
            successor._disjoint(left, right)
        self.identity = successor._identity(self.root)
        self.prior_identity = successor._identity(self.archive.root)
        require(
            self.identity["head"] == scope.HEAD and self.prior_identity["head"] == BASE,
            "unexpected source acquisition",
        )
        self.inputs = api.Inputs(self.root)
        self.loaded = SimpleNamespace(root=self.root, inputs=self.inputs, head=scope.HEAD)
        self.lineage = api.document(self.inputs.read(TRANSITION, TRANSITION_SHA))
        self.selection = api.document(self.inputs.read(SELECTOR, SELECTOR_SHA))
        # Reconstruct the accepted field and keep its entire native input set live
        # throughout this (potentially long) separate whole-source operation.
        self.scope_guard = scope.Acquisition(self.root)
        with rr._directory(self.root, scope.DIRECTORY) as directory:
            fcntl.flock(directory, fcntl.LOCK_SH)
            self.scoped = api.document(self.inputs.read(scope.APPLICATION, SCOPE_SHA))
            self.scope_manifest = self.inputs.ref(self.scoped["manifest"])
            actual = self.scope_guard.complete(
                self.scope_manifest["primary"]["path"],
                self.scope_manifest["skeptic"]["path"],
                self.scoped["acceptance"]["path"],
                self.scoped["applied_at"],
            )
            self.scope_guard.saved(scope.APPLICATION, actual)
            self.scope_guard.check()
        self.scientists = set()
        for key in ("primary", "skeptic"):
            ref = self.scope_manifest[key]
            raw = self.inputs.read(ref["path"], ref["sha256"])
            md = self.inputs.read(
                str(Path(ref["path"]).with_name("review.md")), ref["markdown_sha256"]
            )
            review = rr.parse_review_bundle(
                ref["path"], raw, md, self.root / "schema/record_review.yaml"
            )
            self.scientists.add(review["reviewer"]["identity"])
        self.implementation = [
            FrozenFile.capture(Path(__file__)),
            FrozenFile.capture(Path(scope.__file__)),
            FrozenFile.capture(Path(transition.__file__)),
        ]
        prior = api.document(
            self.archive.read(ARCHIVE_ENDPOINT, self.lineage["predecessor_endpoint_sha256"])
        )
        stage = self.archive.ref(prior["manifest"])
        receipt = self.archive.ref(prior["receipt"])
        request = self.archive.ref(stage["request"])
        require(
            prior["root"] == str(self.archive.root)
            and prior["producer"] == stage["producer"]
            and receipt["manifest"] == prior["manifest"]
            and receipt["state"] == "COMPLETE"
            and not receipt["recovery_required"]
            and not receipt["release_approval_added"]
            and request["predecessor"] == stage["predecessor"] == receipt["predecessor"],
            "foreign or incomplete original endpoint",
        )
        self.prior = {
            "kind": "successor",
            "identity": self.prior_identity,
            **{k: prior[k] for k in ("stage", "manifest", "receipt", "producer")},
            "publication_beforeimages": stage["publication_beforeimages"],
            "publication_proof": None,
            "historical_reviews": request["predecessor"]["historical_reviews"],
        }
        successor._ancestry(self.root, self.prior)
        self.prior_owners = api.baseline_inventory(self.root, BASE)
        require(
            stage["after_inventory"] == self.prior_owners and len(self.prior_owners) == 3368,
            "original source inventory disagrees with Git",
        )
        self.owners = api.baseline_inventory(self.root, scope.HEAD)
        require(
            len(self.owners) == 9980 and transition.inventory_digest(self.owners) == scope.CATALOG,
            "incoming live inventory differs",
        )
        steps = self.lineage["source_steps"]
        require(
            [x["revision"] for x in steps if x["revision"] != scope.FIX]
            == [s["revision"] for s in self.selection["steps"]]
            and len(steps) == 18
            and self.scoped["historical_application_authority"] is None
            and self.scoped["whole_intake_admission"] is False,
            "wrong selection or component authority",
        )
        by_rev = {row["revision"]: row for row in steps}
        for step in self.selection["steps"]:
            compare_original(self.root, self.originals, step, by_rev[step["revision"]])
        for path, pin in self.lineage["live_source_sha256"].items():
            if pin is not None:
                self.inputs.read(path, pin)
        for path, pin in self.lineage["protected_cas_owner_sha256"].items():
            require(
                self.prior_owners[path] == self.owners[path] == pin, "changed protected CAS owner"
            )
        self.predecessor = None
        self.check()

    def check(self):
        require(
            self.identity == successor._identity(self.root)
            and self.prior_identity == successor._identity(self.archive.root),
            "selected Git identity changed",
        )
        self.inputs.verify()
        self.originals.verify()
        self.archive.verify()
        for f in self.implementation:
            f.verify()
        successor._CAPTURE.verify()
        # This guard checks the exact same current owner population and every
        # input of the primary, skeptical and native technical field reviews.
        self.scope_guard.check()
        require(
            all(
                not os.path.lexists(self.root / p)
                for p, pin in self.lineage["live_source_sha256"].items()
                if pin is None
            ),
            "formerly absent publication path appeared",
        )
        if self.predecessor is not None:
            self.predecessor.check()

    def prepared(self):
        return {
            "schema_version": 1,
            "state": "PREPARED",
            "capability": CAPABILITY,
            "source_acquisition": self.identity,
            "source_drafts_root": str(self.originals.root),
            "archive_identity": self.prior_identity,
            "predecessor": self.prior,
            "selector": {"path": SELECTOR, "sha256": SELECTOR_SHA},
            "lineage": {"path": TRANSITION, "sha256": TRANSITION_SHA},
            "component_application": {"path": scope.APPLICATION, "sha256": SCOPE_SHA},
            "native_source_steps": 18,
            "original_intake_pairs": 17,
            "native_owners": len(self.owners),
            "owner_inventory_sha256": scope.CATALOG,
            "source_sha256": self.lineage["live_source_sha256"],
            "protected_cas_owner_sha256": self.lineage["protected_cas_owner_sha256"],
            "historical_receipt_coverage": self.lineage["receipt_coverage"],
            "operator": {f.path.name: api.sha(f.content) for f in self.implementation},
            "source_producer": {k: api.sha(v[0]) for k, v in successor._CAPTURE.files.items()},
            "runtime": successor._CAPTURE.runtime,
            "requested_action": ACTION,
            "historical_component_authority": None,
            "source_binding_edges": 0,
            "release_approval": False,
            "maintained_writes": [],
            "apply_requires_strict_predecessor": True,
        }

    def target(self):
        return {
            "target_id": TARGET_ID,
            "kind": "snapshot_row",
            "label": "Prepared native source inventory for generation",
            "path": MANIFEST,
            "selector": "prepared",
            "semantic_digest": {
                "algorithm": "sha256",
                "sha256": api.sha(self.inputs.read(MANIFEST)),
                "description": "Exact prepared whole-source acquisition manifest bytes",
            },
            "owner_paths": [
                {
                    "repository": successor.REPOSITORY,
                    "path": MANIFEST,
                    "role": "generation source inventory",
                }
            ],
        }

    def acceptance(self, name):
        md = str(Path(name).with_name("review.md"))
        ref = {
            "path": name,
            "sha256": api.sha(self.inputs.read(name)),
            "markdown_sha256": api.sha(self.inputs.read(md)),
            "target_id": TARGET_ID,
            "assessment_id": "disposition",
        }
        report, target, assessment, dims, inputs = successor._review(
            self.loaded, ref, scientific=False
        )
        expected = {
            MANIFEST: api.sha(self.inputs.read(MANIFEST)),
            SELECTOR: SELECTOR_SHA,
            TRANSITION: TRANSITION_SHA,
            scope.APPLICATION: SCOPE_SHA,
        }
        require(
            target == self.target()
            and dims == DIMS
            and len(report["targets"]) == 1
            and report["scope"]["coverage"] == "full"
            and all(inputs.get(p) == d for p, d in expected.items())
            and not any(f["status"] in {"open", "deferred"} for f in report["findings"]),
            "technical review omits exact source scope",
        )
        require(
            report["reviewer"]["identity"] not in self.scientists
            and report["reviewer"]["independence"] == "independent"
            and report["reviewer"].get("independence_basis")
            and rr.timestamp(self.scoped["applied_at"])
            <= rr.timestamp(report["finished_at"])
            <= rr.timestamp(rr.utc_now()),
            "independent, current whole-source technical acceptance required",
        )
        require(
            any(
                e["evidence_id"] in assessment["evidence_ids"]
                and e["reference"] == MANIFEST
                and e["support"] == "supports"
                and e.get("snapshot_sha256") == expected[MANIFEST]
                for e in report["evidence"]
            ),
            "assessment omits prepared bytes",
        )
        return ref

    def complete(self, acceptance):
        require(
            self.inputs.read(MANIFEST) == api.encoded(self.prepared()), "prepared source differs"
        )
        ref = self.acceptance(acceptance)
        self.predecessor = successor.Predecessor(self.root, self.prior)
        require(
            api.hashes(self.predecessor.owners) == self.prior_owners,
            "native predecessor owner set differs",
        )
        self.check()
        return {
            "schema_version": 1,
            "state": "COMPLETE",
            "capability": CAPABILITY,
            "root": str(self.root),
            "manifest": {"path": MANIFEST, "sha256": api.sha(self.inputs.read(MANIFEST))},
            "acceptance": ref,
            "authorized_action": ACTION,
            "historical_component_authority": None,
            "source_binding_edges": 0,
            "release_approval": False,
            "maintained_writes": [],
        }


def store(a, relative, value):
    require(relative in {MANIFEST, APPLICATION}, "unknown output")
    with rr._directory(a.root, DIRECTORY, create=True) as directory:
        fcntl.flock(directory, fcntl.LOCK_EX)
        path = a.root / relative
        a.check()
        if os.path.lexists(path):
            require(a.inputs.read(relative) == api.encoded(value), "conflicting existing evidence")
            a.check()
        else:
            with reserve_receipt_outputs(path, backup_paths=()) as (handle,):

                def recheck():
                    a.check()
                    if handle.tell():
                        require(
                            FrozenFile.capture(path).content == api.encoded(value),
                            "written evidence differs",
                        )

                finish_receipt(handle, path, value, recheck)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["prepare", "apply", "verify"])
    for name in ("root", "originals", "archive"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--acceptance")
    parser.add_argument("--sha256")
    args = parser.parse_args()
    a = Acquisition(args.root, args.originals, args.archive)
    if args.action == "prepare":
        product, path = a.prepared(), MANIFEST
    elif args.action == "apply":
        require(args.acceptance, "select an independent prepared-manifest review")
        product, path = a.complete(args.acceptance), APPLICATION
    else:
        require(args.sha256, "select the exact completed endpoint digest")
        record = api.document(a.inputs.read(APPLICATION, args.sha256))
        product = a.complete(record["acceptance"]["path"])
        require(
            api.encoded(product) == a.inputs.read(APPLICATION), "completed source endpoint differs"
        )
        a.check()
        print(product["state"], args.sha256)
        return
    store(a, path, product)
    print(product["state"], api.sha(api.encoded(product)))


if __name__ == "__main__":
    main()
