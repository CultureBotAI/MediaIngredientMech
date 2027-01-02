"""Read-only qualification of a bounded parse cache against the #1303 producer.

Never install this as a historical producer or issue a receipt from here. The
private functions use the captured admission bytecode. Their only new dependency
is the parse reader. The captured module and its global bindings stay intact.
"""

from collections import OrderedDict
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import CodeType, FunctionType

from mediaingredientmech.curate.review_metrics import Measurements

PARSER = "scripts/record_review.py"
SCHEMA = "schema/record_review.yaml"
ADMISSION = "src/mediaingredientmech/curate/stable_id_adoption.py"
PINS = {
    PARSER: "95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d",
    SCHEMA: "229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb",
    ADMISSION: "bdcbb9c7cd639f7d0cc27e6e57ce6317b390c1924591cd23bc8a68481242a404",
}
CAPACITY = 8


def _check(test, msg):
    if not test:
        raise ValueError(msg)


def _digest(data):
    return sha256(data).hexdigest()


class _Reader:
    """Private to one pass. Only the pinned, read-only _reviews consumes documents."""

    def __init__(self, api, capture, loaded, metrics):
        self.capture = capture
        self.metrics = metrics
        self.inputs = loaded.inputs
        self.pins = dict(loaded.request["review_inputs"])
        self.files = {}
        for name, pin in PINS.items():
            data = capture.files[name][0]
            _check(_digest(data) == pin, "unsupported captured producer: " + name)
            frozen = api.FrozenFile.capture(self.inputs.root / name)
            _check(frozen.content == data, "producer content differs: " + name)
            self.files[name] = frozen
        self.native = capture.script(PARSER)
        self.entries = OrderedDict()
        self.hits = self.misses = self.high_water = 0

    def script(self, name):
        _check(name == PARSER, "unexpected historical script")
        return self

    def _key(self, path, raw, markdown, schema_path):
        _check(schema_path == self.inputs.root / SCHEMA, "wrong review schema path")
        result = [path]
        for name, data in ((path, raw), (str(Path(path).with_name("review.md")), markdown)):
            _check(type(data) is bytes, "mutable review bytes")
            pin = _digest(data)
            _check(pin == self.pins.get(name), "unbound review bytes: " + name)
            frozen = self.inputs.files[name]
            _check(
                frozen.path == self.inputs.root / name and frozen.content == data,
                "review input differs: " + name,
            )
            frozen.verify()
            result.append(pin)
        for name in (SCHEMA, PARSER):
            self.files[name].verify()
            pin = _digest(self.capture.files[name][0])
            _check(pin == PINS[name], "producer changed: " + name)
            result.append(pin)
        return tuple(result)

    def parse_review_bundle(self, *args):
        with self.metrics.stage("input_validation"):
            key = self._key(*args)
        if key in self.entries:
            self.entries.move_to_end(key)
            self.hits += 1
            return deepcopy(self.entries[key])
        with self.metrics.stage("native_parse"):
            document = self.native.parse_review_bundle(*args)
        with self.metrics.stage("input_validation"):
            _check(self._key(*args) == key, "input changed during parse")
        # Only commit a successful, isolated parse to the LRU.
        stored = deepcopy(document)
        if len(self.entries) == CAPACITY:
            self.entries.popitem(last=False)
        self.entries[key] = stored
        self.misses += 1
        self.high_water = max(self.high_water, len(self.entries))
        return document

    def source_provenance(self, root, report):
        with self.metrics.stage("git_provenance"):
            return self.native.source_provenance(root, report)


def _private(function, **bindings):
    """Reuse exact code and defaults with a separate globals dict. No module edits."""
    copy = FunctionType(
        function.__code__,
        {**function.__globals__, **bindings},
        function.__name__,
        function.__defaults__,
        function.__closure__,
    )
    copy.__kwdefaults__ = dict(function.__kwdefaults__) if function.__kwdefaults__ else None
    return copy


def _bind(api, capture):
    """Check live functions against separately compiled pinned bytes, not module aliases."""
    raw = capture.files[ADMISSION][0]
    _check(_digest(raw) == PINS[ADMISSION], "unsupported admission source")
    code = compile(raw, str(capture.root / ADMISSION), "exec", dont_inherit=True)
    expected = {item.co_name: item for item in code.co_consts if isinstance(item, CodeType)}
    for name in ("_admitted", "_reviews", "keys", "require", "digest", "sha"):
        func = getattr(api, name)
        _check(
            isinstance(func, FunctionType)
            and func.__globals__ is vars(api)
            and func.__code__ == expected[name]
            and func.__defaults__ is None
            and (
                func.__kwdefaults__ == {"scientific": True}
                and func.__kwdefaults__["scientific"] is True
                if name == "_reviews"
                else func.__kwdefaults__ is None
            ),
            "changed admission binding: " + name,
        )


def validate_reviews(api, capture, loaded, passed, *, pilot=False):
    """Run admission with fresh state. The caller supplies a verified, pinned capture.

    Progress is provisional until this function and the caller's final manifest
    and inventory checks have succeeded. No cached result authorizes any action.
    """
    metrics = Measurements()
    with metrics.stage("setup"):
        capture.verify()
        _check(
            api._CAPTURE is capture
            and capture.root == loaded.inputs.root
            and capture.load("mediaingredientmech.curate.stable_id_adoption") is api,
            "wrong admission capture",
        )
        _bind(api, capture)
        reader = _Reader(api, capture, loaded, metrics)
        reviews = _private(api._reviews, _CAPTURE=reader)
        admitted = api._admitted

    def evaluate(current, refs, payload):
        with metrics.stage("decision"):
            reviews(current, refs, payload)
        passed(payload)

    try:
        with metrics.stage("admission"):
            if pilot:
                first = loaded.payloads[0]
                row = loaded.decisions[first["operation_id"]]
                evaluate(loaded, [row["primary"], row["skeptic"]], first)
            else:
                _private(admitted, _reviews=evaluate)(loaded)
        with metrics.stage("producer_recheck"):
            capture.verify()
            _bind(api, capture)
            _check(reader.pins == loaded.request["review_inputs"], "review pins changed")
        return {
            "hits": reader.hits,
            "parses": reader.misses,
            "max_entries": reader.high_water,
            "capacity": CAPACITY,
            "stages": metrics.totals,
        }
    finally:
        reader.entries.clear()
