"""Capture the native correction and the independently qualified December source adapter."""

import builtins
import types
from pathlib import Path

ENTRY = "mediaingredientmech.curate.curation_successor"
BASE = "src/mediaingredientmech/curate/adoption_producer.py"
PUBLISHER = "src/mediaingredientmech/curate/stable_publication_producer.py"
LOADER = "src/mediaingredientmech/curate/qualified_correction_producer.py"
QUALIFICATION = "src/mediaingredientmech/curate/expanded_source_qualification.py"
CLI = "src/mediaingredientmech/curate/qualified_correction.py"
GUIDE = "docs/EXPANDED_SOURCE_CORRECTION.md"
CAPABILITY = "reviewed-four-owner-correction-after-qualified-intake-v1"


def _loader(root, path):
    raw = (root / path).read_bytes()
    module = types.ModuleType("_source_qualification_loader")
    module.__file__ = str(root / path)
    module.__dict__["__builtins__"] = vars(builtins)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module, raw


def load(root: Path, loader_bytes: bytes):
    publisher_loader, pub_raw = _loader(root, PUBLISHER)
    original, publisher = publisher_loader.load(root, pub_raw)
    helper, helper_raw = _loader(root, BASE)
    helper.ENTRY, helper.LOADER = ENTRY, LOADER
    helper.MODULES = (ENTRY, *helper.MODULES)
    helper.SCRIPTS = tuple(
        dict.fromkeys((*helper.SCRIPTS, *original.files, QUALIFICATION, CLI, GUIDE))
    )
    capture, correction = helper.load(root, loader_bytes)
    if capture.files[BASE][0] != helper_raw or any(
        capture.files[name][0] != frozen[0] for name, frozen in original.files.items()
    ):
        raise ValueError("December correction and original publisher captures disagree")

    module = types.ModuleType("_qualified_december_predecessor")
    module.__file__ = str(root / QUALIFICATION)

    def imported(name, globals=None, locals=None, fromlist=(), level=0):
        if (
            level == 0
            and name == "mediaingredientmech.curate"
            and fromlist == ("stable_sssom_publication",)
        ):
            return types.SimpleNamespace(stable_sssom_publication=publisher)
        return capture.imported(name, globals, locals, fromlist, level)

    module.__dict__["__builtins__"] = {**vars(builtins), "__import__": imported}
    exec(compile(capture.files[QUALIFICATION][0], module.__file__, "exec"), module.__dict__)
    module.__dict__["_EXECUTED_MODULE"] = capture.files[QUALIFICATION][0]
    ordinary_loaded = correction.Loaded

    # The base is the Loaded class in this fresh private native capture.
    class QualifiedLoaded(ordinary_loaded):  # type: ignore[misc, valid-type]
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.predecessor.bind_operations(self.request["operations"])
            self.context["current_canonical_obligations"] = self.predecessor.item.final_holds
            for payload in self.payloads:
                payload["current_canonical_obligations"] = self.predecessor.item.final_holds[
                    payload["mim_id"]
                ]

    # Only this newly captured implementation selects the four-owner predecessor.
    # Earlier source and publication receipts continue through their original loaders.
    correction.CAPABILITY = CAPABILITY
    correction.Predecessor = module.Predecessor
    correction.qualification_main = module.main
    correction.Loaded = QualifiedLoaded
    capture.verify()
    original.verify()
    return capture, correction
