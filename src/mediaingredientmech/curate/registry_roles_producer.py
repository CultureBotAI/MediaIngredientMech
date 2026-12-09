"""Capture explicit registry roles without changing earlier publisher closures (#1972)."""

import types

DIRECTORY = "src/mediaingredientmech/curate/"
LOADER = DIRECTORY + "registry_roles_producer.py"
QUALIFIED = DIRECTORY + "qualified_publication_producer.py"
CLI = DIRECTORY + "registry_roles_publication.py"
GUIDE = "docs/REGISTRY_ROLES_PUBLICATION.md"
MODULE = "mediaingredientmech.curate.registry_roles"


def load(root, loader_bytes):
    raw = (root / QUALIFIED).read_bytes()
    qualified = types.ModuleType("_roles_qualified_publication")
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
                    "mediaingredientmech.curate.registry_rows",
                    "mediaingredientmech.primary_mapping_methods",
                )
                helper.SCRIPTS = (
                    *helper.SCRIPTS,
                    QUALIFIED,
                    CLI,
                    GUIDE,
                    DIRECTORY + "registry_publication_producer.py",
                    DIRECTORY + "registry_publication.py",
                    "docs/REGISTRY_SSSOM_PUBLICATION.md",
                )
                return original_load(root, selected_loader)

            helper.load = capture
        return helper, content

    qualified._module, qualified.LOADER = module, LOADER
    capture, pub = qualified.load(root, loader_bytes)
    pub.require(
        capture.files[QUALIFIED][0] == raw, "qualified publisher changed during composition"
    )
    roles = capture.load(MODULE)
    original_selection, original_reviews = pub._selection, pub._reviews
    original_policy = pub._retention_policy

    def admission(loaded, draft):
        pin = loaded.request["review_inputs"].get(roles.INDEX)
        pub.require(pin is not None, "explicit pinned registry-role admission index required")
        index = loaded.inputs.read(roles.INDEX, pin)
        script = capture.script("scripts/record_review.py")
        result, pins = roles.apply(
            index,
            draft,
            read=loaded.inputs.read,
            parse_review_bundle=script.parse_review_bundle,
            schema=loaded.root / "schema/record_review.yaml",
            source_provenance=lambda report: script.source_provenance(loaded.root, report),
        )
        loaded.registry_inputs = {roles.INDEX: pin, **pins}
        result["context"]["registry_admission_inputs"] = loaded.registry_inputs
        result["context"]["registry_admission_capability"] = roles.CAPABILITY
        return result

    def selection(loaded):
        return admission(loaded, original_selection(loaded))

    def reviews(loaded, selected):
        original_reviews(loaded, selected)
        for ref in loaded.request["reviews"]:
            _, source = pub._bundle(loaded, ref)
            pub.require(
                all(source.get(path) == pin for path, pin in loaded.registry_inputs.items()),
                "publication review omits registry-role admission evidence",
            )

    pub._selection, pub._reviews = selection, reviews
    pub._registry_admission = admission
    pub._retention_policy = lambda request: (
        original_policy(request) + " Explicit registry roles retain the complete prior selection, "
        "historical rows and source tokens in registry_row_admission.prior_selection. "
        "No parent decision or mandatory hold is changed."
    )
    capture.verify()
    return capture, pub
