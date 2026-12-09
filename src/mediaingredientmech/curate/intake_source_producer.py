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
    # The recorded native loader authenticates every original file before it
    # can compile even the first dependency. Retain the manifest and source
    # checkout guards through all later calls using the returned successor.
    guarded = current._ProducerBytes(
        {root: pins}, identities={root: identity}, metadata=tuple(inputs.files.values())
    )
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
