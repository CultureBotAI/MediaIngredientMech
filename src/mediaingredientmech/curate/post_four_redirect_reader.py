"""Read-only successor inspection for the two historical redirects in MIM #1587.

The original December source operator reopens the completed four-owner endpoint.
A separate private capture of the #1592 operator validates both proposed records.
"""

import argparse
import copy
import types
from pathlib import Path

from mediaingredientmech.curate import curation_successor as ordinary
from mediaingredientmech.curate import qualified_correction, qualified_publication

CAPABILITY = "inspect-historical-redirects-after-qualified-four-v1"
KIND = "completed-qualified-four-for-historical-redirects-v1"
SOURCE = "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
PROSPECTIVE = "18177bf08a69784be9f5f575c5c91da8c5968d8b"
PROSPECTIVE_CAPTURE = "828f94c0c37a6cd35ac945c47d6e0adf2a3b8636e8419af7f14e554a37ab6400"
CAPTURE_BLOB = (
    "eb1570bd80139b3902b453c34dfddc2683bded50:"
    "reports/successor_sssom_20261208/prospective-correction-validator-2072/native-capture.json"
)
RESTORATION = "5395aec07b81fa5777773bb07eb8cc26b3c08822"
FOUR = {"MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288"}
PAIR = {
    "MIM:0001818": (
        "MIM:0002307",
        "CHEBI:66870",
        "06a625f7a10ffabb5fef7cf79d16f429c76154d425f1ad319fde3e01dda20875",
        "dd7af9d0c792d8cc28b3a99ef0ac1afc6dc889babede905244385044a9b001c8",
    ),
    "MIM:0001897": (
        "MIM:0001884",
        "CHEBI:53437",
        "f5b09b8da89dfc6072d8de8b485690e9fdffc31a75225e4eb16eef7b40ed0485",
        "9d0cbd1edfc11b749c75ae66ad227d84de93eee0a814e9be7c43cf98d5454c0a",
    ),
}
DIRECTORY = "src/mediaingredientmech/curate/"
RESTORE_LOADER = DIRECTORY + "curation_successor_producer.py"
ISSUE = "https://github.com/CultureBotAI/MediaIngredientMech/issues/1587"
ORIGINAL_REVIEW = ISSUE + "#issuecomment-7279013127"
HISTORICAL_SCOPE = {
    "MIM:0001818": {
        "original_source": "MediaDive653",
        "property_hold": "NA-STRUCTURE: retained scutellarin formula/InChI/SMILES",
    },
    "MIM:0001897": {
        "original_source": "MediaDive1030",
        "property_hold": "Six-water name with dry/generic nickel-sulfate metadata",
    },
}


def check(condition, message):
    if not condition:
        raise ValueError("Post-four redirect inspection: " + message)


def source_reader(prospective_root=None):
    """Use the installed native source reader and retain its own nested historical guards."""
    if prospective_root is not None:
        api = ordinary.native()
        root = api.root_path(prospective_root, "prospective source operator")
        check(
            ordinary._identity(root)["head"] == PROSPECTIVE
            and all(
                Path(module.__file__).resolve().parents[3] == root
                for module in (qualified_correction, qualified_publication)
            )
            and ordinary._CAPTURE.root == root,
            "install the exact prospective operator from the selected physical checkout",
        )
        adapter = Path(__file__).resolve().parents[3]
        ordinary._disjoint(root, adapter)
        raw = api.git(adapter, "--no-replace-objects", "cat-file", "blob", CAPTURE_BLOB)
        check(api.sha(raw) == PROSPECTIVE_CAPTURE, "reviewed prospective capture differs")
        witness = api.document(raw)
        pins = witness["publication_files"]
        check(tree_pins(root, PROSPECTIVE, pins) == pins, "prospective program Git blobs differ")
        check(ordinary._CAPTURE.runtime == witness["runtime"], "prospective runtime differs")
        inputs = api.Inputs(root)
        for name, pin in pins.items():
            inputs.read(name, pin)
        source, _ = qualified_correction.implementation()
        publication, publisher = qualified_publication.implementation()
        for program, field in ((source, "source_files"), (publication, "publication_files")):
            receipt = program.receipt(inputs)
            check(
                program.root == root
                and receipt["files"] == witness[field]
                and receipt["runtime"] == witness["runtime"]
                and receipt["selected_context"]
                == {"git_revision": PROSPECTIVE, "state": "git_commit", "changed_inputs": {}},
                "native prospective program or runtime differs from the reviewed capture",
            )
            program.check_context(root, PROSPECTIVE)
        inputs.verify()
        return publication, publisher
    capture, publisher = qualified_publication.implementation()
    pins = tree_pins(capture.root, SOURCE, capture.files)
    check(
        {n: publisher.native().sha(f[0]) for n, f in capture.files.items()} == pins,
        "installed qualified publication provider differs from the December source",
    )
    capture.verify()
    return capture, publisher


def tree_pins(repository, revision, names):
    api = ordinary.native()
    return {
        n: api.sha(
            api.git(repository, "--no-replace-objects", "cat-file", "blob", f"{revision}:{n}")
        )
        for n in sorted(names)
    }


def restoration_reader(root, claw=None):
    """Authenticate the original #1592 native producer before executing target bytes."""
    # The December ordinary capture has exactly one additional dependency.
    names = set(ordinary._CAPTURE.files) - {"src/mediaingredientmech/inventory_categories.py"}
    pins = tree_pins(Path(__file__).resolve().parents[3], RESTORATION, names)
    api = ordinary.native()
    sources, heads = {root: pins}, {}
    if claw is not None:
        claw.verify()
        ordinary._disjoint(root, claw.root)
        sources[claw.root] = api.hashes(claw.files)
        heads[claw.root] = claw.head
    guard = ordinary._ProducerBytes(
        sources, identities={root: ordinary._identity(root)}, heads=heads
    )
    capture, engine = guard.load(root, RESTORE_LOADER)
    check(
        {name: api.sha(item[0]) for name, item in capture.files.items()} == pins,
        "original restoration capture membership differs",
    )
    guard.verify()
    capture.verify()
    return guard, capture, engine


def bind_routes(operations, older, current):
    """Keep all four reviewed source/target records byte-identical across the intake."""
    check(
        len(operations) == 2 and {op["mim_id"] for op in operations} == PAIR.keys(),
        "select exactly the two historical redirects",
    )
    for op in operations:
        owner, identifier, rejected_hash, target_hash = PAIR[op["mim_id"]]
        proof = op["representative_restoration"]
        target = proof["target"]
        check(
            ISSUE in op["issues"]
            and proof["scope"] == "historical_name_record_route_only"
            and (target["mim_id"], target["identifier"], target["sha256"])
            == (owner, identifier, target_hash)
            and op["before"]["sha256"] == rejected_hash
            and op["after_path"] == op["before"]["path"],
            "rejected source or historical route differs",
        )
        for path, digest in ((op["before"]["path"], rejected_hash), (target["path"], target_hash)):
            check(
                older.get(path) == current.get(path) == digest,
                "redirect source or live target changed across the qualified intake",
            )


def old_operation_holds(older, identifier):
    """Distinguish a terminal adoption from a selected operation with malformed holds."""
    api = ordinary.native()
    lookup = getattr(older, "inherited_holds", None)
    check(callable(lookup) or older.reference["kind"] == "adoption", "unsupported old hold lookup")
    reported = lookup(identifier) if lookup is not None else None
    current = older
    for _ in range(ordinary.MAX_SUCCESSOR_ANCESTRY + 2):
        # The original 1118cc679 terminal stores its authenticated reference.
        # Its class predates both the successor flag and inherited_holds().
        kind = current.reference["kind"]
        if kind == "adoption":
            check(reported is None, "old hold report differs from the adoption boundary")
            return []
        check(kind == "successor", "unsupported old predecessor")
        if identifier in current.loaded.operations:
            holds = current.loaded.operations[identifier]["residual_holds"]
            check(
                isinstance(holds, list)
                and all(isinstance(item, dict) for item in holds)
                and api.digest(holds) == api.digest(reported),
                "old operation holds differ from the authenticated structured list",
            )
            return copy.deepcopy(holds)
        current = current.loaded.predecessor
    raise ValueError("Post-four redirect inspection: old hold ancestry exceeds native limit")


def reviewed_proposal(api, loaded, payload):
    """Bind the physical proposal that supplied the native row's parsed afterimage."""
    reference = loaded.operations[payload["mim_id"]]["proposal"]
    api.keys(reference, {"path", "sha256"})
    name = reference["path"]
    frozen = loaded.inputs.files.get(name)
    check(frozen is not None, "native row has no frozen proposal input")
    raw = frozen.content
    digest = api.sha(raw)
    check(reference["sha256"] == digest, "proposal reference needs the actual SHA-256")
    check(
        api.digest(api.load_yaml(raw)) == api.digest(payload["after"]),
        "frozen proposal differs from the native row's afterimage",
    )
    frozen.verify()
    return {"path": name, "sha256": digest}


def check_prospective_endpoint(manifest):
    """Bind the original correction producer and pre-application target to the selected revision."""
    producer = manifest["producer"]
    origin = producer["generation_origin"]["git_context"]
    target = producer["selected_context"]
    check(
        manifest["identity"]["head"]
        == target["git_revision"]
        == origin["git_revision"]
        == PROSPECTIVE
        and origin["state"] == "git_commit"
        and not origin["changed_inputs"]
        and not (producer["files"].keys() & target["changed_inputs"].keys()),
        "completed correction selects a different prospective producer or target",
    )


def read_four(root, endpoint_ref, prospective_root=None):
    """Select the actual endpoint using the original native publication reader."""
    root = ordinary.native().root_path(root, "completed four-owner checkout")
    capture, pub = source_reader(prospective_root)
    ordinary._disjoint(capture.root, root)
    files = pub.native().Inputs(root)
    endpoint = pub._successor(root, endpoint_ref, files)
    if prospective_root is not None:
        check_prospective_endpoint(endpoint.manifest)
    result = endpoint.verify_native()
    check(
        result["status"] == "COMPLETE_CURRENT_SOURCE_SUCCESSOR"
        and result["release_approval_added"] is False,
        "incomplete original source application",
    )
    # The native check proves ancestry, seven protected owners and exactly four postimages.
    final = pub._cas_correction_steps(endpoint)[-1]
    loaded = endpoint.loaded
    check(
        final["root"] == str(root)
        and {op["mim_id"] for op in final["operations"]} == FOUR
        and len(final["after"]) == 9980
        and final["after"] == loaded.after_inventory,
        "qualified four or expanded inventory differs",
    )
    endpoint.check()
    capture.verify()
    files.verify()
    return capture, files, endpoint


class FourPredecessor:
    """Expose only the verified predecessor fields required by the #1592 inspector."""

    def __init__(self, target, reference, prospective_root=None):
        api = ordinary.native()
        api.keys(
            reference,
            {"kind", "identity", "endpoint", "publication_beforeimages", "historical_reviews"},
        )
        check(reference["kind"] == KIND, "unknown predecessor kind")
        self.target = api.root_path(target, "new redirect checkout")
        self.root = api.root_path(reference["identity"]["root"], "completed source")
        ordinary._disjoint(self.target, self.root)
        ordinary._disjoint(self.target, ordinary._CAPTURE.root)
        if prospective_root is not None:
            adapter = Path(__file__).resolve().parents[3]
            ordinary._disjoint(self.target, adapter)
            ordinary._disjoint(self.root, adapter)
        self.reference = copy.deepcopy(reference)
        check(ordinary._identity(self.root) == reference["identity"], "source Git identity differs")
        api.git(
            self.target,
            "--no-replace-objects",
            "merge-base",
            "--is-ancestor",
            reference["identity"]["head"],
            ordinary._identity(self.target)["head"],
        )
        self.capture, self.files, self.endpoint = read_four(
            self.root, reference["endpoint"], prospective_root
        )
        loaded = self.endpoint.loaded
        qualified = loaded.predecessor
        self.older = qualified.item.before
        self.history = qualified.history
        ordinary._disjoint(self.target, loaded.claw.root)
        self.source_context = loaded.source_context
        self.canonical_holds = copy.deepcopy(qualified.item.final_holds)
        check(
            loaded.context["current_canonical_obligations"] == self.canonical_holds
            and reference["historical_reviews"] == [spec for spec, _, _ in self.history],
            "original history or four-owner canonical holds differ",
        )
        for physical in self.endpoint.closure()["predecessor"]:
            if Path(physical).is_absolute():
                ordinary._disjoint(self.target, Path(physical))
        for _, inputs, _ in self.history:
            ordinary._disjoint(self.target, inputs.root)
        self.owners = api.inventory(self.root)
        check(
            api.hashes(self.owners) == self.endpoint.manifest["after_inventory"],
            "completed four-owner inventory differs",
        )
        self.maintained = {
            **self.owners,
            **{
                name: ordinary.FrozenFile.capture(self.root / name)
                for name in (*api.AGGREGATES, *ordinary.LEDGERS, ordinary.MARKER)
            },
        }
        self.marker = self.maintained[ordinary.MARKER]
        self.publication = ordinary._optional(self.root, ordinary.PUBLICATION)
        self.parents = ordinary._parents(self.root, ordinary.PUBLICATION)
        check(
            ordinary._optional_hashes(self.publication)
            == reference["publication_beforeimages"]
            == self.endpoint.manifest["publication_beforeimages"],
            "four mapping beforeimages/absences differ",
        )
        self.check()

    def inherited_holds(self, identifier):
        check(identifier in PAIR, "owner outside the two redirect scope")
        # The four-only predecessor rejects other owners. The native older
        # chain supplies their actual last known residuals. bind() separately
        # proves these source and target bytes survived every later interval.
        return old_operation_holds(self.older, identifier)

    def bind(self, operations):
        api = ordinary.native()
        bind_routes(operations, api.hashes(self.older.owners), api.hashes(self.owners))
        for op in operations:
            expected = api.digest(self.inherited_holds(op["mim_id"]))
            check(
                all(
                    api.digest(op[field]) == expected
                    for field in ("inherited_holds", "residual_holds")
                ),
                "requested holds differ from the complete authenticated old operation holds",
            )

    def check(self):
        check(
            ordinary._identity(self.root) == self.reference["identity"],
            "source Git identity changed",
        )
        self.capture.verify()
        self.files.verify()
        self.endpoint.check()
        ordinary._optional_check(self.root, self.publication)
        ordinary._check_parents(self.parents)
        for item in self.maintained.values():
            item.verify()


def _inspect_captured(root, request, frozen, revision, prospective_root=None):
    """Run the unmodified native #1592 inspector in a fresh private capture."""
    api = ordinary.native()
    root = api.root_path(root, "redirect checkout")
    inputs = api.Inputs(root)
    path = ordinary._path(root, request).relative_to(root).as_posix()
    req = api.document(inputs.read(path))
    check(
        isinstance(req, dict) and req.get("capability") == CAPABILITY,
        "wrong redirect inspection capability",
    )
    predecessor = FourPredecessor(root, req["predecessor"], prospective_root)
    predecessor.bind(req["operations"])
    claw = predecessor.endpoint.loaded.claw
    check(req["claw_root"] == str(claw.root), "original Claw acquisition required")
    guard, capture, engine = restoration_reader(root, claw)
    original_loaded = engine.Loaded

    def selected(target, reference):
        check(target == root and reference == predecessor.reference, "source predecessor changed")
        predecessor.check()
        return predecessor

    class RedirectLoaded(original_loaded):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            predecessor = self.predecessor
            predecessor.bind(self.request["operations"])
            continuity = {
                "source_provider_revision": SOURCE if prospective_root is None else PROSPECTIVE,
                "restoration_provider_revision": RESTORATION,
                "adapter_sha256": api.sha(frozen.content),
                "adapter_revision": revision,
                "current_canonical_obligations": predecessor.canonical_holds,
                "source_closure_sha256": engine.native().digest(predecessor.endpoint.closure()),
            }
            if prospective_root is not None:
                continuity["source_operator_capture_sha256"] = PROSPECTIVE_CAPTURE
            self.context["qualified_predecessor_obligations"] = continuity
            for payload in self.payloads:
                payload["proposal"] = reviewed_proposal(engine.native(), self, payload)
                payload["qualified_predecessor_obligations"] = copy.deepcopy(continuity)
                payload["historical_redirect_scope"] = {
                    **HISTORICAL_SCOPE[payload["mim_id"]],
                    "source": ORIGINAL_REVIEW,
                    "scope": "historical_name_record_route_only",
                    "withheld": [
                        "source entity",
                        "occurrences",
                        "quantities",
                        "rejected aliases",
                        "provisional roles",
                        "release claims",
                    ],
                }

    engine.CAPABILITY, engine.Predecessor, engine.Loaded = CAPABILITY, selected, RedirectLoaded
    result = engine.inspect(root, request)
    guard.verify()
    capture.verify()
    inputs.verify()
    frozen.verify()
    return result


def inspect(root, request, *, prospective_root=None):
    """Run the installed adapter's committed bytes in a fresh namespace for each inspection."""
    api = ordinary.native()
    path = Path(__file__).absolute()
    repository = path.parents[3]
    name = path.relative_to(repository).as_posix()
    frozen = ordinary.FrozenFile.capture(path)
    revision = api.git(repository, "--no-replace-objects", "rev-parse", "HEAD").decode().strip()
    committed = api.git(
        repository, "--no-replace-objects", "cat-file", "blob", f"{revision}:{name}"
    )
    check(frozen.content == committed, "installed redirect adapter differs from its commit")
    implementation = types.ModuleType("_captured_post_four_redirect_reader")
    implementation.__file__ = str(path)
    exec(compile(committed, str(path), "exec", dont_inherit=True), implementation.__dict__)
    result = implementation._inspect_captured(root, request, frozen, revision, prospective_root)
    frozen.verify()
    check(
        api.git(repository, "--no-replace-objects", "rev-parse", "HEAD").decode().strip()
        == revision,
        "installed redirect adapter revision changed",
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_subparsers(dest="operation", required=True)
    provision = mode.add_parser("check-operators", help="Verify the two native operator captures.")
    provision.add_argument("--restoration-root", required=True, type=Path)
    reader = mode.add_parser("inspect", help="Inspect two proposals against a completed source.")
    reader.add_argument("--root", required=True, type=Path)
    reader.add_argument("--request", required=True, type=Path)
    for command in (provision, reader):
        command.add_argument(
            "--prospective-operator",
            type=Path,
            help="Use the installed #2081 operator from this exact 18177 checkout.",
        )
    args = parser.parse_args()
    if args.operation == "check-operators":
        original, _ = source_reader(args.prospective_operator)
        root = ordinary.native().root_path(args.restoration_root, "restoration checkout")
        if args.prospective_operator is not None:
            ordinary._disjoint(Path(__file__).resolve().parents[3], root)
            ordinary._disjoint(original.root, root)
            operator_identity = ordinary._identity(original.root)
            restoration_identity = ordinary._identity(root)
        guard, capture, _ = restoration_reader(root)
        result = {
            "source_provider_revision": (
                SOURCE if args.prospective_operator is None else PROSPECTIVE
            ),
            "source_files": len(original.files),
            "restoration_provider_revision": RESTORATION,
            "restoration_files": len(capture.files),
            "endpoint_reopened": False,
            "scientific_approval_added": False,
        }
        if args.prospective_operator is not None:
            result["source_operator_capture_sha256"] = PROSPECTIVE_CAPTURE
            result["source_operator"] = operator_identity
            result["restoration_target"] = restoration_identity
            result["runtime"] = original.runtime
        guard.verify()
        capture.verify()
        if args.prospective_operator is not None:
            original.check_context(original.root, PROSPECTIVE)
            check(
                ordinary._identity(original.root) == operator_identity
                and ordinary._identity(root) == restoration_identity,
                "operator or restoration checkout changed during preflight",
            )
    else:
        result = inspect(args.root, args.request, prospective_root=args.prospective_operator)
    print(ordinary.native().encoded(result).decode())


if __name__ == "__main__":
    main()
