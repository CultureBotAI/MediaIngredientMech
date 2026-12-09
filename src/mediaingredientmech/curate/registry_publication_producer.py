"""Separately capture the registry-sibling counterpart to qualified publication (#1955)."""

import types

DIRECTORY = "src/mediaingredientmech/curate/"
LOADER = DIRECTORY + "registry_publication_producer.py"
QUALIFIED = DIRECTORY + "qualified_publication_producer.py"
CLI = DIRECTORY + "registry_publication.py"
GUIDE = "docs/REGISTRY_SSSOM_PUBLICATION.md"
MODULE = "mediaingredientmech.curate.registry_rows"


def load(root, loader_bytes):
    # Configure only freshly compiled private loaders. Earlier operator files and
    # captures are neither edited nor used as if they had produced this extension.
    raw = (root / QUALIFIED).read_bytes()
    qualified = types.ModuleType("_registry_qualified_publication")
    qualified.__file__ = str(root / QUALIFIED)
    exec(compile(raw, qualified.__file__, "exec"), qualified.__dict__)
    original_module = qualified._module

    def module(root, relative):
        helper, content = original_module(root, relative)
        if relative == qualified.BASE:
            original_load = helper.load

            def capture(root, selected_loader):
                helper.MODULES = (
                    *helper.MODULES,
                    MODULE,
                    "mediaingredientmech.primary_mapping_methods",
                )
                helper.SCRIPTS = (*helper.SCRIPTS, QUALIFIED, CLI, GUIDE)
                return original_load(root, selected_loader)

            helper.load = capture
        return helper, content

    qualified._module, qualified.LOADER = module, LOADER
    capture, pub = qualified.load(root, loader_bytes)
    pub.require(
        capture.files[QUALIFIED][0] == raw, "qualified publisher changed during composition"
    )
    registry = capture.load(MODULE)
    # The original source Endpoint authenticates this native publication receipt
    # contract during historical verification. Keep it, as the qualified publisher
    # does; the separately captured code and explicit selection identify this opt-in.
    original_selection, original_reviews = pub._selection, pub._reviews
    original_policy = pub._retention_policy

    def admission(loaded, draft):
        pin = loaded.request["review_inputs"].get(registry.INDEX)
        pub.require(pin is not None, "explicit pinned registry admission index required")
        index = loaded.inputs.read(registry.INDEX, pin)
        script = capture.script("scripts/record_review.py")
        result, pins = registry.apply(
            index,
            draft,
            read=loaded.inputs.read,
            parse_review_bundle=script.parse_review_bundle,
            schema=loaded.root / "schema/record_review.yaml",
            source_provenance=lambda report: script.source_provenance(loaded.root, report),
        )
        loaded.registry_inputs = {registry.INDEX: pin, **pins}
        result["context"]["registry_admission_inputs"] = loaded.registry_inputs
        result["context"]["registry_admission_capability"] = registry.CAPABILITY
        return result

    def selection(loaded):
        # This performs the complete original qualified source check first. The
        # scientific pair alone can never substitute for a completed source.
        return admission(loaded, original_selection(loaded))

    def reviews(loaded, selected):
        original_reviews(loaded, selected)
        for ref in loaded.request["reviews"]:
            _, source = pub._bundle(loaded, ref)
            pub.require(
                all(source.get(path) == pin for path, pin in loaded.registry_inputs.items()),
                "publication review omits registry admission evidence",
            )

    pub._selection, pub._reviews = selection, reviews
    pub._registry_admission = admission
    pub._retention_policy = lambda request: (
        original_policy(request)
        + " Explicit paired registry metadata replacements retain their complete prior selection, "
        "historical rows and source tokens in registry_row_admission.prior_selection. "
        "No parent decision or mandatory hold is changed."
    )
    capture.verify()
    return capture, pub
