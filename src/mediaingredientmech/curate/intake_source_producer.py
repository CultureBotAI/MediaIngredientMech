"""Reopen the exact historical successor that signed the December intake (#1873)."""

MANIFEST = "reports/native_expanded_intake_20261209/prepared-guarded.json"
MANIFEST_SHA256 = "a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e"
LOADER = "src/mediaingredientmech/curate/curation_successor_producer.py"


def reopen(current, source_root):
    api = current.native()
    root = api.root_path(source_root, "original December intake")
    inputs = api.Inputs(root)
    prepared = api.document(inputs.read(MANIFEST, MANIFEST_SHA256))
    identity = prepared["source_acquisition"]
    pins = prepared["source_producer"]
    current.require(
        current._identity(root) == identity
        and pins.keys() == current._CAPTURE.files.keys()
        and prepared["runtime"] == current._CAPTURE.runtime,
        "original intake acquisition, successor file set or runtime differs",
    )
    # The original successor constructs its own nested guard when reopening a
    # predecessor. Both compilers must authorize the same physical ancestor.
    # Select all ancestor and Claw code through the existing native chain.
    references = current._ancestry(root, prepared["predecessor"])
    ancestors = current._producer_bytes(references)
    sources = {root: pins}
    for ancestor_root in ancestors.roots:
        current._disjoint(root, ancestor_root)
        sources[ancestor_root] = {
            str(path.relative_to(ancestor_root)): api.sha(frozen.content)
            for path, frozen in ancestors.files.items()
            if path.is_relative_to(ancestor_root)
        }
    guarded = current._ProducerBytes(
        sources,
        identities={**ancestors.identities, root: identity},
        metadata=(*ancestors.metadata, *inputs.files.values()),
        heads=ancestors.heads,
        absences=ancestors.absences,
    )
    ancestors.verify()
    capture, original = guarded.load(root, LOADER)
    current.require(
        capture is original._CAPTURE
        and {name: api.sha(raw) for name, (raw, _) in capture.files.items()} == pins
        and capture.runtime == prepared["runtime"],
        "reopened successor differs from the signed intake producer",
    )
    native_verify = capture.verify

    def verify():
        native_verify()
        guarded.verify()

    capture.verify = verify
    capture.verify()
    return original
