"""Reopen an accepted intake source for the native Claw candidate generator only."""

import os

from mediaingredientmech.curate import intake_source_expansion as source


class Endpoint:
    def __init__(self, target, ref, value):
        api = source.api
        self.target = api.root_path(target, "generation")
        self.target_identity = source.successor._identity(self.target)
        self.reference = value
        source.require(
            ref["path"] == source.APPLICATION
            and value.get("state") == "COMPLETE"
            and value.get("capability") == source.CAPABILITY,
            "select the actual complete source application",
        )
        self.root = api.root_path(value["root"], "accepted source")
        original = api.Inputs(self.root)
        source.require(
            original.ref(ref) == value,
            "generation reference is not the original native application",
        )
        prepared = original.ref(value["manifest"])
        self.acquisition = source.Acquisition(
            self.root, prepared["source_drafts_root"], prepared["archive_identity"]["root"]
        )
        actual = source.reopen(self.acquisition, ref["sha256"])
        source.require(
            actual == value and self.acquisition.predecessor is not None,
            "reopened native source acquisition differs",
        )
        self.held = original
        self.target_files = api.Inputs(self.target)
        self.target_files.read(ref["path"], ref["sha256"])
        self.target_files.read(value["manifest"]["path"], value["manifest"]["sha256"])
        api.git(
            self.target,
            "merge-base",
            "--is-ancestor",
            source.scope.HEAD,
            self.target_identity["head"],
        )
        self.absent = []
        for name, pin in self.acquisition.lineage["live_source_sha256"].items():
            if pin is None:
                self.absent.append(self.target / name)
                source.require(
                    not api.git(self.target, "ls-tree", self.target_identity["head"], "--", name),
                    "formerly absent source tracked in the generation target",
                )
            else:
                raw = self.target_files.read(name, pin)
                source.require(
                    raw == source.scope._tracked(self.target, self.target_identity["head"], name),
                    "generation target commit has different maintained source",
                )
        source.require(
            api.baseline_inventory(self.target, self.target_identity["head"])
            == self.acquisition.owners,
            "generation target commit contains a different source inventory",
        )
        self.check()

    def check(self):
        self.held.verify()
        self.acquisition.check()
        self.target_files.verify()
        source.require(
            source.successor._identity(self.target) == self.target_identity,
            "generation target identity changed",
        )
        source.transition.check_live_owner_inventory(
            source.api.inventory(self.target), self.acquisition.owners
        )
        source.require(
            all(not os.path.lexists(path) for path in self.absent),
            "formerly absent publication file appeared at the generation target",
        )

    def _accepted_predecessor(self):
        predecessor = self.acquisition.predecessor
        if predecessor is None:
            raise ValueError("Intake source expansion: accepted predecessor is missing")
        return predecessor

    def verify_native(self):
        self._accepted_predecessor().verify_native()
        self.check()

    def closure(self):
        return {
            "reference": self.reference,
            "generation_target": self.target_identity,
            "source_inventory_sha256": source.scope.CATALOG,
            "source_manifest": self.reference["manifest"],
            "source_application_sha256": source.api.sha(self.held.read(source.APPLICATION)),
            "predecessor": self._accepted_predecessor().closure(),
            "protected_cas_owner_sha256": self.acquisition.lineage["protected_cas_owner_sha256"],
            "generation_input_only": True,
        }
