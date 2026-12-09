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
ORIGINAL_REVISION = "e16099f31eeea8d902698e677a66a8ace5deb7ff"
ORIGINAL_PUBLISHER_FILES = "dff82878d109262f17b5f2b23598114f1f94d3c4e1dce7aaec6ec013196a6f0c"
ORIGINAL_CORRECTION_FILES = {
    QUALIFICATION: "cc17d8521bd94aa84b2f92bd7fd144238150c313f1a2d8bb3a2e4c6db0b12d4e",
    LOADER: "f5af2e618925e9f8b3af41ef96759021147ec95d8ed2f94f6a65d8acd00f4448",
    CLI: "f3910b000c8edce10706e65569eb95ba2755a498dedcbca87170d44c47f5bbbf",
    GUIDE: "366d73e14121302c1ca02e0995713768f18f1d0c4680ba23cbf5923d01dcebd2",
}


def _loader(root, path):
    raw = (root / path).read_bytes()
    module = types.ModuleType("_source_qualification_loader")
    module.__file__ = str(root / path)
    module.__dict__["__builtins__"] = vars(builtins)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module, raw


def recorded_operator_inputs(publisher, reference):
    """Authenticate the original qualification compiler, source revision and runtime before execution."""
    api, native = publisher.native(), publisher.successor_native()
    api.keys(
        reference,
        {"identity", "module_sha256", "captured_original_runtime", "captured_original_files"},
    )
    identity, pins = reference["identity"], reference["captured_original_files"]
    publisher.require(
        identity["head"] == ORIGINAL_REVISION
        and reference["captured_original_runtime"] == publisher._CAPTURE.runtime
        and reference["module_sha256"] == ORIGINAL_CORRECTION_FILES[QUALIFICATION]
        and api.digest(pins) == ORIGINAL_PUBLISHER_FILES,
        "unsupported historical qualification operator, file map or runtime",
    )
    api.git(publisher._CAPTURE.root, "merge-base", "--is-ancestor", ORIGINAL_REVISION, "HEAD")
    root = api.root_path(identity["root"], "recorded qualification operator")
    publisher.require(
        native._identity(root) == identity, "recorded qualification Git identity differs"
    )
    inputs = api.Inputs(root)
    for path, digest in {**pins, **ORIGINAL_CORRECTION_FILES}.items():
        publisher.require(
            inputs.read(path, digest) == api.git(root, "show", ORIGINAL_REVISION + ":" + path),
            "qualification input differs from the recorded Git source: " + path,
        )
    return inputs


def recorded_qualification(publisher, reference, inputs, *, intake_guard=None):
    """Load the exact recorded correction compiler and retain all nested native execution guards."""
    api, native = publisher.native(), publisher.successor_native()
    root = inputs.root
    sources = {root: {name: api.sha(item.content) for name, item in inputs.files.items()}}
    identities = {root: reference["identity"]}
    metadata, heads, absences = (), {}, ()
    if intake_guard is not None:
        intake_guard.verify()
        for ancestor in intake_guard.roots:
            native._disjoint(root, ancestor)
            sources[ancestor] = {
                str(path.relative_to(ancestor)): api.sha(item.content)
                for path, item in intake_guard.files.items()
                if path.is_relative_to(ancestor)
            }
        identities.update(intake_guard.identities)
        metadata, heads, absences = intake_guard.metadata, intake_guard.heads, intake_guard.absences
    guard = native._ProducerBytes(
        sources, identities=identities, metadata=metadata, heads=heads, absences=absences
    )
    captured, correction = guard.load(root, LOADER)
    implementation = correction.qualification_main.__globals__
    original = implementation["publication"]._CAPTURE
    publisher.require(
        {path: api.sha(raw) for path, (raw, _) in original.files.items()}
        == reference["captured_original_files"]
        and original.runtime == captured.runtime == reference["captured_original_runtime"]
        and {path: api.sha(raw) for path, (raw, _) in captured.files.items()} == sources[root]
        and api.sha(implementation["_EXECUTED_MODULE"]) == reference["module_sha256"],
        "reopened original qualification differs from its native captures",
    )

    def check():
        publisher._CAPTURE.verify()
        guard.verify()
        inputs.verify()
        original.verify()
        captured.verify()
        if intake_guard is not None:
            intake_guard.verify()

    check()
    return implementation, check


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

    def open_qualification(source_root, manifest, files):
        selected = manifest["qualification_producer"]
        current_pins = {p: publisher.native().sha(raw) for p, (raw, _) in original.files.items()}
        if selected["captured_original_files"] == current_pins and selected[
            "module_sha256"
        ] == publisher.native().sha(capture.files[QUALIFICATION][0]):
            reader = module.Qualification
            check = None
        else:
            inputs = recorded_operator_inputs(publisher, selected)
            # The native intake authenticates the acquisition, its producer and all older
            # producer roots. Its guard is also the parent of any recorded subprocess.
            predecessor = publisher._intake_implementation(source_root).source.successor
            intake_guard = predecessor.subprocess._authenticated_producer_guard
            historical, check = recorded_qualification(
                publisher, selected, inputs, intake_guard=intake_guard
            )
            reader = historical["Qualification"]
        item = reader(
            source_root,
            manifest["historical_four_root"],
            manifest["expanded_application"]["sha256"],
            replay_operator=True,
        )
        if check is not None:
            # The prospective transaction must continue to protect its historical loader,
            # CLI and guide as well as the original qualification's 46 publisher inputs.
            for path, digest in ORIGINAL_CORRECTION_FILES.items():
                item.operator.inputs.read(path, digest)
            original_check = item.check

            def verify():
                original_check()
                files.verify()
                check()

            item.check = verify
            item.check()
        return item

    class SelectedPredecessor(module.Predecessor):
        def __init__(self, target, reference):
            super().__init__(target, reference, open_qualification=open_qualification)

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
    correction.Predecessor = SelectedPredecessor
    correction.qualification_main = module.main
    correction.Loaded = QualifiedLoaded
    capture.verify()
    original.verify()
    return capture, correction
