"""Reviewed source-to-permanent-MIM candidate products, separate from grounding (#1299).

This product grants no production permission. Neither an alias nor an external
mapping can authorize a source identity. Native scientific reports must assess
the entire source row, every occurrence, and the current owning record.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import tempfile
import types
import weakref
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Protocol, TypedDict, runtime_checkable

from mediaingredientmech.export import culturemech_replay
from mediaingredientmech.export import reviewed_sssom as external
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export import source_conservation as conservation
from mediaingredientmech.export import source_input_selection as source_selection
from mediaingredientmech.export.sssom_withdrawals import MANIFEST as WITHDRAWAL_POLICY
from mediaingredientmech.mapping_scope import _load_yaml
from mediaingredientmech.review_claims import payload_sha256
from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH,
    MIM_PREFIX,
    REGISTRY_PATH,
    parse_registry,
    validate_id,
    validate_records,
)


@runtime_checkable
class _ProducerCapture(Protocol):
    """The private captured-byte loader's required execution interface (#1309)."""

    def start_context(self, root: Path) -> str: ...

    def check_context(self, root: Path, head: str) -> None: ...

    def bind(self, inputs: _Inputs) -> None: ...

    def receipt(self, inputs: _Inputs) -> dict[str, Any]: ...

    def validate_receipt(self, receipt: dict[str, Any], inputs: _Inputs) -> dict[str, Any]: ...


# The loader supplies this object before compiling the private implementation.
# A missing/incompatible capture cannot enter an inspection or export operation.
_PRODUCER_CAPTURE: object = globals().get("_PRODUCER_CAPTURE")


def _require_capture() -> _ProducerCapture:
    if not isinstance(_PRODUCER_CAPTURE, _ProducerCapture):
        raise ValueError("Source identity candidate: captured producer is unavailable")
    return _PRODUCER_CAPTURE


class _Occurrence(TypedDict):
    position: int
    row: dict[str, str]


CAPABILITY = "reviewed-source-bindings-v1"
SUBSET_CAPABILITY = "reviewed-original-source-subset-v1"
REPOSITORY = "CultureBotAI/MediaIngredientMech"
HELPER = "scripts/record_review.py"
SCHEMA = "schema/record_review.yaml"
EXTERNAL_SOURCE = "mappings/ingredient_mappings.sssom.tsv"
# Capture selection runs before private modules load. Specify the capsule here
# independently of any previously imported public culturemech_replay module.
PRODUCER_RESOURCES = tuple(
    "src/mediaingredientmech/export/_culturemech_capsule/v1/" + name
    for name in (
        "manifest.json",
        "intake.culturemech.py.txt",
        "intake.culturemech_review.py.txt",
        "export.reviewed_sssom.py.txt",
        "curie.py.txt",
        "review_claims.py.txt",
        "sssom_metadata.py.txt",
        "synonym_policy.py.txt",
    )
)
PRODUCER_PATHS = (
    "src/mediaingredientmech/export/source_bindings.py",
    "src/mediaingredientmech/export/reviewed_sssom.py",
    "src/mediaingredientmech/export/reviewed_sssom_release.py",
    "src/mediaingredientmech/export/sssom_current_selection.py",
    "src/mediaingredientmech/export/sssom_withdrawals.py",
    "src/mediaingredientmech/validation/frozen_release_proof.py",
    "src/mediaingredientmech/native_acquisition.py",
    "src/mediaingredientmech/stable_ids.py",
    "src/mediaingredientmech/review_claims.py",
    "src/mediaingredientmech/mapping_scope.py",
    "src/mediaingredientmech/curie.py",
    "src/mediaingredientmech/synonym_policy.py",
    "src/mediaingredientmech/sssom_metadata.py",
    "src/mediaingredientmech/identity_projection.py",
    "src/mediaingredientmech/export/source_producer.py",
    "src/mediaingredientmech/export/culturemech_replay.py",
    "src/mediaingredientmech/export/culturemech_replay_process.py",
    "src/mediaingredientmech/export/source_input_selection.py",
    "src/mediaingredientmech/export/source_conservation.py",
    "src/mediaingredientmech/export/culturemech_layout.py",
    *PRODUCER_RESOURCES,
)
PRODUCER_AUXILIARY = ("uv.lock", "pyproject.toml", ".python-version")
ALGORITHM = "mim-source-identity-sha256-v1"
PAYLOAD_DESCRIPTION = (
    "Entire source row, all exact occurrences, proposed owner bytes, mapping status and holds"
)
SOURCE_FIELDS = (
    "subject_id",
    "subject_label",
    "predicate_id",
    "object_id",
    "object_label",
    "mapping_justification",
    "comment",
)


def _require(condition, message):
    if not condition:
        raise ValueError("Source identity candidate: " + message)


def _keys(value, fields):
    _require(isinstance(value, dict) and set(value) == set(fields), "unexpected/missing fields")


def _json(value):
    return (
        json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    ).encode()


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _table(raw, required):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")
    fields = reader.fieldnames
    _require(
        fields and len(set(fields)) == len(fields) and set(required) <= set(fields),
        "invalid TSV columns",
    )
    rows = list(reader)
    _require(all(None not in row and None not in row.values() for row in rows), "malformed TSV row")
    return rows


def _sssom_rows(raw):
    """Skip only initial metadata; quoted hash-prefixed lines are TSV data (#1405)."""
    lines = raw.decode("utf-8").splitlines(keepends=True)
    end = 0
    while end < len(lines) and lines[end].startswith("#"):
        end += 1
    return _table("".join(lines[end:]).encode("utf-8"), ("subject_id", "predicate_id", "object_id"))


def source_selector(position, source_id):
    """Exact native snapshot-row selector; display labels are never a key."""
    return json.dumps(
        {"source_position": position, "source_id": source_id}, sort_keys=True, separators=(",", ":")
    )


def graph_id(mim_id):
    """Disambiguate the graph prefix without changing the permanent concept URI."""
    return validate_id(mim_id).replace("MIM:", "MIM.ingredient:", 1)


def expand_mim(value):
    canonical = value.replace("MIM.ingredient:", "MIM:", 1)
    return MIM_PREFIX + validate_id(canonical).split(":", 1)[1]


class _Inputs:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.hashes: dict[str, str] = {}
        self.bytes: dict[str, bytes] = {}
        self.absent: set[Path] = set()
        self.reports: dict[str, tuple[dict[str, Any], dict[str, str], dict[str, str]]] = {}
        self.cm_replay = None
        self.cm_external_proof = None
        self.cm_required_inputs = {}
        self.combined_conservation = False
        self.git_head = _require_capture().start_context(self.root)

    def read(self, name, expected=None):
        if isinstance(name, str) and name in self.hashes:
            _require(
                expected is None or self.hashes[name] == expected, "conflicting input pin: " + name
            )
            return self.bytes[name]
        return self._fresh(name, expected)

    def _fresh(self, name, expected=None):
        _require(
            isinstance(name, str)
            and name
            and not Path(name).is_absolute()
            and ".." not in Path(name).parts,
            "input path must be repository-relative",
        )
        path = self.root / name
        _require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink input refused")
        raw = path.read_bytes()
        digest = _sha(raw)
        _require(expected is None or digest == expected, "stale input: " + name)
        _require(
            name not in self.hashes or self.hashes[name] == digest,
            "input changed during read: " + name,
        )
        self.hashes[name], self.bytes[name] = digest, raw
        return raw

    def recheck(self):
        for name, expected in list(self.hashes.items()):
            self._fresh(name, expected)
        for path in self.absent:
            _require(not path.exists() and not path.is_symlink(), "input appeared: " + str(path))
        _require_capture().check_context(self.root, self.git_head)


def _inventory(root):
    paths: list[str] = []
    for category in ("mapped", "unmapped"):
        directory = root / "data/ingredients" / category
        _require(
            directory.is_dir() and not directory.is_symlink(), "missing/aliased record directory"
        )
        paths.extend(p.relative_to(root).as_posix() for p in directory.glob("*.yaml"))
    return sorted(paths)


def _native(inputs):
    raw = inputs.read(HELPER)
    inputs.read(SCHEMA)
    module = types.ModuleType("source_identity_native_review")
    module.__file__ = str(inputs.root / HELPER)
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def _required_checks_pass(report: dict[str, Any], target_id: str) -> None:
    """Required checks explicitly covering this target must pass (#1308).

    Native global checks enumerate all targets; scope is never inferred from
    names or prose. Non-applicable/pending/blocked results are not successful
    required checks, including if the native status vocabulary later expands.
    """
    blocking = [
        check["check_id"]
        for check in report["checks"]
        if check["required"] and target_id in check["target_ids"] and check["status"] != "passed"
    ]
    _require(
        not blocking,
        "required native checks are not passed for " + target_id + ": " + ", ".join(blocking),
    )


def _assessment(inputs, native, reference, payload, required_inputs):
    _keys(reference, {"path", "target_id", "assessment_id"})
    path = reference["path"]
    markdown = str(Path(path).with_name("review.md"))
    _require(
        path in inputs.hashes and markdown in inputs.hashes, "native report pair must be pinned"
    )
    if path not in inputs.reports:
        report = native.parse_review_bundle(
            path, inputs.bytes[path], inputs.bytes[markdown], inputs.root / SCHEMA
        )
        provenance = native.source_provenance(inputs.root, report)
        _require(
            provenance["status"] not in {"invalid", "unverified"},
            "invalid native report provenance",
        )
        _require(
            report["repository"] == REPOSITORY
            and report["completion"] == "completed"
            and report["scientific_review"] is True,
            "requires completed native scientific review",
        )
        source_inputs = {item["path"]: item["sha256"] for item in report["source"]["inputs"]}
        for name, expected in source_inputs.items():
            inputs.read(name, expected)
        inputs.reports[path] = report, provenance, source_inputs
    report, provenance, source_inputs = inputs.reports[path]
    _require(
        all(source_inputs.get(name) == digest for name, digest in required_inputs.items()),
        "native report omits current source/occurrence/owner/ledger inputs",
    )
    targets = {item["target_id"]: item for item in report["targets"]}
    assessments = {item["assessment_id"]: item for item in report["assessments"]}
    target = targets.get(reference["target_id"], {})
    assessment = assessments.get(reference["assessment_id"], {})
    _require(
        target.get("kind") == "snapshot_row"
        and target.get("path") == payload["source_path"]
        and target.get("selector")
        == source_selector(payload["source_position"], payload["source_id"])
        and target.get("semantic_digest")
        == {
            "algorithm": ALGORITHM,
            "sha256": payload_sha256(payload),
            "description": PAYLOAD_DESCRIPTION,
        },
        "native target does not bind complete identity payload",
    )
    owners = [(item["repository"], item["path"]) for item in target.get("owner_paths", [])]
    _require(
        owners == [(REPOSITORY, payload["owner_record"] or payload["source_path"])],
        "native target owner differs",
    )
    _require(
        assessment.get("target_ids") == [reference["target_id"]]
        and assessment.get("area") == "identity"
        and reference["target_id"] in report["scope"]["reviewed_target_ids"],
        "native identity assessment differs",
    )
    dimensions = {item["name"]: item["value"] for item in assessment.get("dimensions", [])}
    _require(
        dimensions.get("source_identity_scope") == "all_source_occurrences",
        "identity scope must explicitly cover all occurrences",
    )
    conclusion = dimensions.get("source_identity_disposition")
    _require(
        conclusion in {"same_material", "withhold"}, "missing explicit source identity disposition"
    )
    supported = conclusion == "same_material"
    if supported:
        _required_checks_pass(report, reference["target_id"])
        _require(
            assessment["outcome"] == "supported"
            and report["verdict"] in {"pass", "pass_with_limitations", "needs_curation"},
            "unsupported native identity verdict",
        )
        _require(
            not any(
                reference["target_id"] in item["target_ids"]
                and item["status"] in {"open", "deferred"}
                for item in report["findings"]
            ),
            "unresolved native finding",
        )
        evidence = {item["evidence_id"]: item for item in report["evidence"]}
        _require(
            any(
                evidence[key]["kind"] in {"primary_source", "database", "authority"}
                and evidence[key]["support"] == "supports"
                and evidence[key]["reference"] in source_inputs
                and evidence[key].get("snapshot_sha256")
                == source_inputs[evidence[key]["reference"]]
                for key in assessment["evidence_ids"]
            ),
            "source identity requires captured primary evidence",
        )
    return {
        "supported": supported,
        "reviewer": report["reviewer"],
        "reference": reference,
        "assessment": assessment,
        "provenance": provenance,
    }


def _require_unique_source_uris(identifiers: list[str], prefixes: dict[str, str]) -> None:
    """Reject source aliases that denote one URI without assigning an owner (#1310)."""
    seen: dict[str, str] = {}
    for identifier in identifiers:
        prefix, local = identifier.split(":", 1)
        uri = prefixes[prefix] + local
        _require(
            uri not in seen,
            "source IDs have a duplicate expanded URI: " + seen.get(uri, "") + " / " + identifier,
        )
        seen[uri] = identifier


def _integrated_request_inputs(inputs, review, case_key="cases"):
    """Require generic integration evidence without report hash cycles (#1431)."""
    pairs = {}
    for case in review[case_key]:
        for role in ("primary", "skeptic"):
            reference = case[role]
            if reference is None:  # Inspection precedes report creation.
                continue
            _keys(reference, {"path", "target_id", "assessment_id"})
            path = reference["path"]
            _require(isinstance(path, str) and path, "invalid native report path")
            markdown = str(Path(path).with_name("review.md"))
            pair = {path, markdown}
            pinned = pair & review["inputs"].keys()
            if not pinned:
                continue
            _require(pinned == pair, "native report pair must be pinned")
            pairs[path] = markdown
    excluded: set[str] = set()
    if pairs:
        native = _native(inputs)
        for path, markdown in pairs.items():
            # Canonical location, schema, ID and derived Markdown must all agree.
            # Scientific/target admission still runs for every use in _assessment.
            native.parse_review_bundle(
                path, inputs.bytes[path], inputs.bytes[markdown], inputs.root / SCHEMA
            )
            excluded.update((path, markdown))
    return {name: digest for name, digest in review["inputs"].items() if name not in excluded}


def _combined_input(inputs, review, name, *, expected=None, size=None):
    """Read an explicitly selected ordinary input, never a historical absolute path."""
    name = conservation._path(name)
    _require(name in review["inputs"], "combined input must be explicitly pinned: " + name)
    digest = review["inputs"][name]
    _require(expected is None or expected == digest, "combined input pin conflicts: " + name)
    _require(name in inputs.bytes, "combined input was not captured: " + name)
    raw = conservation._pin(inputs.bytes[name], digest)
    _require(inputs.hashes.get(name) == digest, "combined captured pin differs: " + name)
    _require(
        size is None or (type(size) is int and size >= 0 and len(raw) == size),
        "combined input size differs: " + name,
    )
    return raw


def _combined_declaration(rows):
    """Recognize only an advertised profile in actual source-row declarations.

    Historical CM rows without this profile retain their existing limited
    meaning. An advertised malformed/unknown profile cannot fall back to it.
    Unrelated source extra cells remain opaque, including in combined tables
    (#1555); only CM-marked or explicitly advertised rows join this cohort.
    """
    declarations = []
    cohort = []
    for row in rows:
        marked = (
            row.get("source_id", "").startswith(conservation.CM_PREFIX + ":")
            or row.get("projection_contract") == conservation.DOMAIN
        )
        if marked:
            cohort.append(row)
        text = row.get("projection_declaration_json", "")
        if not text:
            continue
        try:
            value = conservation._json(text)
        except ValueError:
            if marked:
                raise
            continue
        scope = value.get("original_source_scope") if type(value) is dict else None
        advertised = type(scope) is dict and bool(
            {"profile", "authorities", "artifacts"} & set(scope)
        )
        if not marked and not advertised:
            continue
        _require(type(value) is dict, "source projection declaration must be an object")
        _require(type(scope) is dict, "source projection scope must be an object")
        if type(scope) is dict and advertised:
            source_selection.validate_scope(scope)
            if not marked:
                cohort.append(row)
            declarations.append(
                (
                    text,
                    row.get("projection_declaration_sha256"),
                    row.get("projection_declaration_path"),
                )
            )
    if not declarations:
        return None
    _require(len(set(declarations)) == 1, "competing combined source declarations")
    declaration = declarations[0]
    for row in cohort:
        _require(
            tuple(
                row.get(key)
                for key in (
                    "projection_declaration_json",
                    "projection_declaration_sha256",
                    "projection_declaration_path",
                )
            )
            == declaration,
            "CM cohort declaration is missing or inconsistent",
        )
    return declaration


def _combined_document(raw):
    value = conservation._json(raw.decode("utf-8"))
    conservation._canonical(value)
    return value


def _combined_kg_inputs(inputs, review, scope):
    """Bind every selected closure member using the maintained receipt-relative join."""
    refs = scope["authorities"]
    owner = _combined_document(inputs.bytes[refs["kg_source_selection"]["path"]])
    receipt = _combined_document(inputs.bytes[refs["kg_source_manifest"]["path"]])
    proof = _combined_document(inputs.bytes[refs["kg_row_reconciliation"]["path"]])
    revision = owner["selected_kgm"]["revision"]
    _require(
        type(revision) is str
        and re.fullmatch(r"[0-9a-f]{40}", revision)
        and type(owner["schema_version"]) is int
        and owner["schema_version"] == 1
        and owner["status"] == "REVIEWED_HISTORICAL_SOURCE_CLOSURE"
        and owner["production_admission"] is False
        and type(receipt["schema_version"]) is int
        and receipt["schema_version"] == 1
        and receipt["upstream_revision"] == revision == proof["kgm_revision"]
        and proof["kg_manifest_sha256"] == refs["kg_transport_manifest"]["sha256"],
        "selected KG closure/revision/transport differs",
    )
    members = receipt["files"]
    _require(type(members) is dict and bool(members), "KG closure has no member inventory")
    base = Path(refs["kg_source_manifest"]["path"]).parent
    required = {}
    for name, pin in members.items():
        name = conservation._path(name)
        _keys(pin, {"sha256", "bytes"})
        path = (base / name).as_posix()
        _combined_input(inputs, review, path, expected=pin["sha256"], size=pin["bytes"])
        _require(path != refs["kg_source_manifest"]["path"], "self-referencing KG closure")
        required[path] = pin["sha256"]
    parent = receipt["parent_manifest"]
    _keys(parent, {"path", "sha256"})
    _require(
        members.get(parent["path"], {}).get("sha256")
        == parent["sha256"]
        == proof["historical_manifest_sha256"],
        "KG historical row-proof parent differs",
    )
    prior = owner["consumed_prior_mim"]
    consumed = receipt["consumed_reviewed"]
    _require(
        conservation._canonical(prior["partition_pins"]) == conservation._canonical(consumed)
        and prior["source_commit"] == consumed["source_commit"] == receipt["mim_revision"]
        and type(consumed["source_commit"]) is str
        and re.fullmatch(r"[0-9a-f]{40}", consumed["source_commit"]),
        "selected prior-consumed MIM provenance differs",
    )
    _keys(
        consumed["files"],
        {
            "manifest.json",
            "ingredient_mappings.sssom.tsv",
            "withheld_mappings.sssom.tsv",
            "mapping-dispositions.tsv",
        },
    )
    for name, digest in consumed["files"].items():
        member = (Path(conservation._path(consumed["directory"])) / name).as_posix()
        _require(members.get(member, {}).get("sha256") == digest, "KG prior partition differs")
    pin_name = "snapshots/mappings/mim_reviewed_release.json"
    _require(
        members.get(pin_name) == {k: prior["committed_pin_record"][k] for k in ("sha256", "bytes")},
        "selected prior release record differs",
    )
    pinned = _combined_document(inputs.bytes[(base / pin_name).as_posix()])
    _require(
        pinned["source_commit"] == consumed["source_commit"]
        and pinned["manifest_sha256"]
        == consumed["manifest_sha256"]
        == consumed["files"]["manifest.json"]
        and pinned["files"] == {k: v for k, v in consumed["files"].items() if k != "manifest.json"},
        "KG prior release record/partitions disagree",
    )
    for role, name in (
        ("kg_full_node_ledger", "full-node-ledger.json"),
        ("kg_full_row_ledger_json", "full-row-ledger.json"),
        ("kg_full_row_ledger_tsv", "full-row-ledger.tsv"),
    ):
        pin = proof["outputs"][name]
        _keys(pin, {"sha256", "bytes", "row_count"})
        source_selection._metadata_counts({"bytes": pin["bytes"], "row_count": pin["row_count"]})
        _require(refs[role]["sha256"] == pin["sha256"], "row-proof ledger pin differs")
        _combined_input(
            inputs, review, refs[role]["path"], expected=pin["sha256"], size=pin["bytes"]
        )
    return required


def _combined_graph_rows(raw):
    """Frozen KG graphs use explicit unquoted TSV; retain the native character ceiling."""
    stream = io.BytesIO(raw)
    fields = stream.readline().rstrip(b"\r\n").decode("utf-8").split("\t")
    _require(
        bool(fields) and all(fields) and len(set(fields)) == len(fields), "invalid KG graph header"
    )
    for field in fields:
        conservation._cell(field)
    yield fields
    for line in stream:
        cells = line.rstrip(b"\r\n").decode("utf-8").split("\t")
        _require(len(cells) == len(fields), "KG graph row width differs")
        for cell in cells:
            conservation._cell(cell)
        yield dict(zip(fields, cells, strict=True))


def _combined_kg_accounting(inputs, scope, result):
    """Recheck original KG positions and full graph incidence, not historical CM offsets."""
    refs = scope["authorities"]

    def role(name):
        return _combined_document(inputs.bytes[refs[name]["path"]])

    owner, proof = role("kg_source_selection"), role("kg_row_reconciliation")
    receipt = role("kg_source_manifest")
    base = Path(refs["kg_source_manifest"]["path"]).parent
    nodes = conservation._read_table(inputs.bytes[refs["kg_nodes"]["path"]])[1]
    occurrences = conservation._read_table(inputs.bytes[refs["kg_occurrences"]["path"]])[1]
    node_ledger, ledger = role("kg_full_node_ledger"), role("kg_full_row_ledger_json")
    fields, tsv = conservation._read_table(
        inputs.bytes[refs["kg_full_row_ledger_tsv"]["path"]], full_row_ledger=ledger
    )
    _require(
        fields
        == (
            "provider",
            "source_id",
            "kg_occurrence_row",
            "combined_global_row",
            "graph_member",
            "graph_row",
            "kg_occurrence_row_sha256",
            "combined_row_sha256",
            "graph_row_sha256",
            "full_row_json",
        ),
        "KG row-ledger columns differ",
    )
    _require(
        type(node_ledger) is list
        and type(ledger) is list
        and len(node_ledger) == len(nodes) == proof["outputs"]["full-node-ledger.json"]["row_count"]
        and len(ledger)
        == len(tsv)
        == len(occurrences)
        == proof["outputs"]["full-row-ledger.json"]["row_count"]
        == proof["outputs"]["full-row-ledger.tsv"]["row_count"],
        "KG original/ledger membership differs",
    )
    providers: dict[str, set[str]] = {name: set() for name in owner["provider_counts"]}
    _require(
        set(providers) <= {"mediadive", "microbedecoder", "metatraits", "metatraits_gtdb"}
        and bool(providers),
        "unknown KG provider",
    )
    expected_nodes: dict[str, dict[int, str]] = defaultdict(dict)
    for ordinal, (node, entry) in enumerate(zip(nodes, node_ledger, strict=True), 1):
        _keys(entry, {"kg_node_row", "node", "combined_global_row", "combined_row"})
        _require(
            type(entry["kg_node_row"]) is int
            and entry["kg_node_row"] == ordinal
            and conservation._canonical(entry["node"]) == conservation._canonical(node),
            "KG original node coordinate/payload differs",
        )
        _require(
            type(entry["combined_global_row"]) is int and entry["combined_global_row"] > 0,
            "invalid historical combined node position",
        )
        scopes = conservation._json(node["providers_json"])
        current = conservation._json(node["current_graph_node_rows_json"])
        _require(
            type(scopes) is list
            and all(type(x) is str and x in providers for x in scopes)
            and len(scopes) == len(set(scopes))
            and type(current) is list
            and Counter(scopes) == Counter(item["provider"] for item in current),
            "KG node provider multiplicity differs",
        )
        for name in scopes:
            providers[name].add(node["source_id"])
        for item in current:
            source, position = item["provider"], item["position"]
            member = f"data/transformed/{source}/nodes.tsv"
            _require(
                type(position) is int and position > 0 and position not in expected_nodes[member],
                "duplicate/invalid graph node coordinate",
            )
            pin = proof["graph_members"][member]
            _require(
                item["row"].get("id") == node["source_id"]
                and type(item["input"]["bytes"]) is int
                and item["input"]["bytes"] >= 0
                and item["input"]["path"] == owner["selected_kgm"]["root"] + "/" + member
                and all(item["input"][k] == pin[k] for k in ("sha256", "bytes")),
                "KG node graph provenance differs",
            )
            expected_nodes[member][position] = conservation._canonical(item["row"])
    expected_edges: dict[str, dict[int, str]] = defaultdict(dict)
    expected_incidence: Counter[tuple[str, int, str]] = Counter()
    media_locators = set()
    provider_counts: Counter[str] = Counter()
    for ordinal, (occurrence, entry, row) in enumerate(
        zip(occurrences, ledger, tsv, strict=True), 1
    ):
        _keys(
            entry,
            {
                "provider",
                "source_id",
                "kg_occurrence_row",
                "kg_occurrence_row_sha256",
                "occurrence",
                "combined_global_row",
                "combined_row_sha256",
                "combined_row",
                "graph_member",
                "graph_sha256",
                "graph_row",
                "graph_row_sha256",
                "graph_full_row",
            },
        )
        _require(
            type(entry["kg_occurrence_row"]) is int
            and entry["kg_occurrence_row"] == ordinal
            and conservation._canonical(entry["occurrence"]) == conservation._canonical(occurrence),
            "KG original occurrence coordinate/payload differs",
        )
        _require(
            type(entry["combined_global_row"]) is int and entry["combined_global_row"] > 0,
            "invalid historical combined occurrence position",
        )
        _require(
            conservation._canonical(conservation._json(row["full_row_json"]))
            == conservation._canonical(entry)
            and all(row[k] == str(entry[k]) for k in fields[:-1]),
            "KG ledger JSON/TSV differs",
        )
        for key, payload in (
            ("kg_occurrence_row_sha256", occurrence),
            ("combined_row_sha256", entry["combined_row"]),
            ("graph_row_sha256", entry["graph_full_row"]),
        ):
            _require(
                entry[key] == _sha(conservation._kg_physical_row_json(payload).encode("utf-8")),
                "KG full row hash differs",
            )
        source, identifier = entry["provider"], entry["source_id"]
        _require(
            source == occurrence["provider"]
            and identifier == occurrence["source_id"]
            and source in providers
            and identifier in providers[source],
            "KG occurrence provider differs",
        )
        member = f"data/transformed/{source}/edges.tsv"
        position = entry["graph_row"]
        _require(
            entry["graph_member"] == member
            and entry["graph_sha256"] == proof["graph_members"][member]["sha256"]
            and type(position) is int
            and position > 0,
            "KG edge provenance differs",
        )
        value = conservation._canonical(entry["graph_full_row"])
        _require(
            expected_edges[member].setdefault(position, value) == value, "conflicting KG graph row"
        )
        expected_incidence[source, position, identifier] += 1
        provider_counts[source] += 1
        if source == "mediadive":
            media_locators.add(occurrence["source_locator"])
    graph_members = proof["graph_members"]
    _require(
        set(graph_members)
        == {f"data/transformed/{p}/{kind}.tsv" for p in providers for kind in ("nodes", "edges")},
        "complete selected graph membership differs",
    )
    actual_incidence: Counter[tuple[str, int, str]] = Counter()
    for member, pin in graph_members.items():
        _keys(pin, {"bytes", "sha256", "row_count", "columns"})
        source_selection._metadata_counts({"bytes": pin["bytes"], "row_count": pin["row_count"]})
        source = Path(member).parent.name
        is_nodes = Path(member).name == "nodes.tsv"
        frozen = "snapshots/" + member
        _require(
            receipt["files"].get(frozen) == {k: pin[k] for k in ("sha256", "bytes")},
            "KG graph is not in selected closure",
        )
        iterator = _combined_graph_rows(inputs.bytes[(base / frozen).as_posix()])
        _require(next(iterator) == pin["columns"], "KG graph columns differ")
        wanted = expected_nodes[member] if is_nodes else expected_edges[member]
        seen, node_ids, count = set(), set(), 0
        for count, row in enumerate(iterator, 1):
            if count in wanted:
                _require(
                    conservation._canonical(row) == wanted[count],
                    "KG graph coordinate/payload differs",
                )
                seen.add(count)
            if is_nodes:
                identifier = row["id"]
                if identifier in providers[source]:
                    _require(identifier not in node_ids, "duplicate selected graph node")
                    node_ids.add(identifier)
            elif source == "mediadive":
                if row["source_assertion_id"] in media_locators or (
                    row["object"] in providers[source] and row["predicate"] == "biolink:has_part"
                ):
                    actual_incidence[source, count, row["object"]] += 1
            else:
                for identifier in {row["subject"], row["object"]} & providers[source]:
                    actual_incidence[source, count, identifier] += 1
        _require(
            count == pin["row_count"] and seen == set(wanted),
            "KG graph complete row coverage differs",
        )
        if is_nodes:
            _require(node_ids == providers[source], "KG graph selected-node coverage differs")
    _require(actual_incidence == expected_incidence, "KG graph converse incidence differs")
    _require(
        result["kg_nodes"] == owner["row_counts"]["kg_source_ids"]
        and result["kg_occurrences"] == owner["row_counts"]["kg_occurrences"]
        and result["kg_provider_occurrences"]
        == dict(provider_counts)
        == {k: v["occurrences"] for k, v in owner["provider_counts"].items()},
        "selected KG physical accounting differs",
    )
    lanes = owner["intended_accepted_cm_v3"]["expected_counts"]
    _require(
        all(
            result["cm_lanes"].get(k, 0) == lanes[k]
            for k in ("positive_inventory", "context_only", "held")
        ),
        "selected CM lanes differ",
    )


def _combined_source_inputs(inputs, review, rows):
    """Conserve actual combined artifacts before creating current native targets.

    This consumes captured originals and the independent inverse. No assembly,
    writer receipt, historical disposition or source label grants approval.
    """
    declared = _combined_declaration(rows)
    if declared is None:
        return {}
    _require(inputs.cm_replay is not None, "combined conservation requires explicit CM replay")
    source = review["source"]
    _require(
        (source["id_column"], source["label_column"], source["occurrence_id_column"])
        == ("source_id", "source_label", "source_id"),
        "combined source columns differ",
    )
    text, digest, path = declared
    declaration = _combined_input(inputs, review, path, expected=digest)
    _require(declaration == text.encode("utf-8"), "inline and selected declarations differ")
    advertised = conservation._json(text)["original_source_scope"]
    # Paths locate the explicit roles; authority digests come independently
    # from the selected request inventory, not from this candidate declaration.
    authorities = {}
    for role, reference in advertised["authorities"].items():
        name = reference["path"]
        _combined_input(inputs, review, name, expected=reference["sha256"])
        authorities[role] = {"path": name, "sha256": review["inputs"][name]}
    scope: dict[str, Any] = {
        "profile": source_selection.PROFILE,
        "authorities": authorities,
        "artifacts": dict(advertised["artifacts"]),
    }
    source_selection.validate_scope(scope)
    selection = inputs.cm_replay
    _require(
        authorities["culturemech_package"]
        == review["culturemech_intake_replay"]
        == {"path": selection.path, "sha256": inputs.hashes[selection.path]},
        "combined CM package differs from actual replay selection",
    )
    artifact_paths = scope["artifacts"]
    for role, key in (("combined_nodes", "nodes"), ("combined_occurrences", "occurrences")):
        _require(artifact_paths[role] == source[key], "combined artifact path differs from source")
        _combined_input(inputs, review, source[key], expected=source[key + "_sha256"])
    artifacts = {
        role: _combined_input(inputs, review, name) for role, name in artifact_paths.items()
    }
    data = source_selection.select_source_inputs(
        inputs.bytes,
        selected_scope=scope,
        declaration=declaration,
        declaration_path=path,
        reviewed_crosswalk=artifacts["obligation_crosswalk"],
        curie_map=_json(source["curie_map"]),
    )
    for role, name in data["selected_metadata_paths"].items():
        _require(
            selection.declaration(selection.proof_paths[role])
            == {"path": name, "sha256": data["consumed_inputs"][name]},
            "combined CM metadata differs from actual replay selection",
        )

    def document(role):
        value = conservation._json(artifacts[role].decode("utf-8"))
        conservation._canonical(value)
        return value

    candidate = {
        "cm": {
            "nodes": artifacts["cm_nodes"],
            "occurrences": artifacts["cm_occurrences"],
            "raw_row_map": document("cm_raw_row_map"),
            "case_crosswalk": document("cm_case_crosswalk"),
        },
        "nodes": artifacts["combined_nodes"],
        "occurrences": artifacts["combined_occurrences"],
        "position_map": document("combined_position_map"),
        "reconciliation": artifacts["cm_reconciliation"],
        "kg_provider_cases": document("kg_provider_cases"),
        "historical_obligations": document("historical_obligations"),
        "obligation_crosswalk": document("obligation_crosswalk"),
    }
    required = {
        **data["consumed_inputs"],
        **{name: review["inputs"][name] for name in artifact_paths.values()},
        path: digest,
    }
    # Historical package members are also authenticated by the actual Selection;
    # all other consumed originals must be explicit current request inputs.
    for name, expected in data["consumed_inputs"].items():
        if name not in selection.required_inputs:
            _combined_input(inputs, review, name, expected=expected)
        else:
            _require(selection.required_inputs[name] == expected, "CM member selection differs")
    required.update(_combined_kg_inputs(inputs, review, scope))
    result = conservation.validate_source_conservation(
        candidate,
        **{
            key: data[key]
            for key in (
                "cm",
                "kg",
                "family_paths",
                "curie_map",
                "historical_obligations",
                "reviewed_crosswalk",
            )
        },
    )
    _combined_kg_accounting(inputs, scope, result)
    inputs.combined_conservation = True
    return required


def _source_capabilities(inputs, cm_proof):
    """Membership follows validated execution, never an input capability claim."""
    capabilities = [CAPABILITY]
    if cm_proof is not None:
        capabilities.append(culturemech_replay.CAPABILITY)
    if inputs.combined_conservation:
        _require(cm_proof is not None, "combined conservation requires completed CM replay")
        capabilities.append(source_selection.PROFILE)
    return capabilities


def _prepare(root, review_path, *, selected_inspection=False, reviewed_subset=False):
    inputs = _Inputs(root)
    positioned = selected_inspection or reviewed_subset
    case_key = "cases"
    if reviewed_subset:
        case_key = "reviewed_cases"
    elif selected_inspection:
        case_key = "inspection_cases"
    if positioned:
        _require_capture().bind(inputs)
    review_path = Path(review_path)
    if review_path.is_absolute():
        review_path = review_path.relative_to(inputs.root)
    review = external._json_bytes(inputs.read(review_path.as_posix()), str(review_path))
    _keys(
        review,
        {
            "schema_version",
            "capability",
            "source",
            "record_inputs",
            "ledger_inputs",
            "inputs",
            "external_review",
            case_key,
        }
        | ({"culturemech_intake_replay"} if "culturemech_intake_replay" in review else set()),
    )
    _require(
        review["schema_version"] == 1
        and review["capability"] == (SUBSET_CAPABILITY if reviewed_subset else CAPABILITY),
        "unsupported contract",
    )
    source = review["source"]
    _keys(
        source,
        {
            "nodes",
            "nodes_sha256",
            "occurrences",
            "occurrences_sha256",
            "id_column",
            "label_column",
            "occurrence_id_column",
            "curie_map",
        },
    )
    _require(source["nodes"] != source["occurrences"], "source and occurrence tables must differ")
    rows = _table(
        inputs.read(source["nodes"], source["nodes_sha256"]),
        (source["id_column"], source["label_column"]),
    )
    occurrences = _table(
        inputs.read(source["occurrences"], source["occurrences_sha256"]),
        (source["occurrence_id_column"],),
    )
    identifiers = [row[source["id_column"]] for row in rows]
    _require(
        len(set(identifiers)) == len(identifiers)
        and all(re.fullmatch(r"[^\s:]+:[^\s]+", value) for value in identifiers),
        "source IDs must be unique CURIEs; labels cannot split an ambiguous entity",
    )
    _require(
        isinstance(source["curie_map"], dict)
        and all(
            _text(key) and isinstance(value, str) and re.match(r"https?://|urn:", value)
            for key, value in source["curie_map"].items()
        )
        and {value.split(":", 1)[0] for value in identifiers} <= set(source["curie_map"]),
        "source namespaces must have explicit URI expansions",
    )
    for prefix, iri in {
        "MIM": MIM_PREFIX,
        "MIM.ingredient": MIM_PREFIX,
        "skos": "http://www.w3.org/2004/02/skos/core#",
        "semapv": "https://w3id.org/semapv/vocab/",
    }.items():
        _require(
            prefix not in source["curie_map"] or source["curie_map"][prefix] == iri,
            "conflicting reserved namespace",
        )
    _require_unique_source_uris(identifiers, source["curie_map"])
    grouped: dict[str, list[_Occurrence]] = {value: [] for value in identifiers}
    for position, row in enumerate(occurrences, 1):
        identifier = row[source["occurrence_id_column"]]
        _require(identifier in grouped, "occurrence has no source entity")
        grouped[identifier].append({"position": position, "row": row})
    inventory = _inventory(inputs.root)
    _require(
        isinstance(review["record_inputs"], dict) and sorted(review["record_inputs"]) == inventory,
        "record_inputs must cover complete current corpus",
    )
    _keys(review["ledger_inputs"], {str(REGISTRY_PATH), str(LIFECYCLE_PATH)})
    for group in ("record_inputs", "ledger_inputs", "inputs"):
        _require(isinstance(review[group], dict), "invalid pinned input inventory")
        for name, digest in review[group].items():
            _require(
                isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest),
                "invalid input digest",
            )
            inputs.read(name, digest)
    registry = parse_registry(inputs.bytes[str(REGISTRY_PATH)], inputs.bytes[str(LIFECYCLE_PATH)])
    records = {name: _load_yaml(inputs.bytes[name].decode()) for name in inventory}
    validate_records(registry, records)
    if "culturemech_intake_replay" in review:
        # Each pass owns the input cache and its replay. A strong back-reference
        # would retain the entire source snapshot into the next validation.
        inputs.cm_replay = culturemech_replay.Selection(
            weakref.proxy(inputs), review["culturemech_intake_replay"]
        )
    if inputs.cm_replay or reviewed_subset:
        inputs.cm_external_proof = _external_proof(inputs, review["external_review"])
        _, _, current_external = inputs.cm_external_proof
        inputs.cm_required_inputs = {
            **(inputs.cm_replay.required_inputs if inputs.cm_replay else {}),
            **review["record_inputs"],
            **review["ledger_inputs"],
            **current_external,
            source["nodes"]: source["nodes_sha256"],
            source["occurrences"]: source["occurrences_sha256"],
        }
    inputs.cm_required_inputs.update(_combined_source_inputs(inputs, review, rows))
    cases = review[case_key]
    if positioned:
        _require(isinstance(cases, list) and bool(cases), "select at least one inspection case")
    else:
        _require(
            isinstance(cases, list) and len(cases) == len(rows), "cases must cover every source row"
        )
    payloads = []
    previous = 0
    for ordinal, case in enumerate(cases, 1):
        _keys(
            case,
            {"source_position", "owner_record", "holds"}
            | ({"source_id"} if positioned else set())
            | (set() if selected_inspection else {"primary", "skeptic"}),
        )
        position = case["source_position"]
        if positioned:
            _require(
                type(position) is int and previous < position <= len(rows),
                "inspection positions must be distinct, in original order and in range",
            )
            _require(case["source_id"] == identifiers[position - 1], "inspection source ID differs")
            previous = position
        else:
            _require(
                type(position) is int and position == ordinal,
                "cases must retain complete source order",
            )
        row = rows[position - 1]
        owner = case["owner_record"]
        _require(
            owner is None or (isinstance(owner, str) and owner in records), "unknown proposed owner"
        )
        _require(
            isinstance(case["holds"], list) and all(_text(item) for item in case["holds"]),
            "invalid scientific holds",
        )
        record = records[owner] if owner else {}
        identifier = row[source["id_column"]]
        payload = {
            "source_definition": source,
            "source_path": source["nodes"],
            "source_position": position,
            "source_id": identifier,
            "source_row": row,
            "occurrence_path": source["occurrences"],
            "occurrences": grouped[identifier],
            "owner_record": owner,
            "owner_record_sha256": review["record_inputs"].get(owner),
            "mim_id": record.get("mim_id"),
            "mapping_status": record.get("mapping_status"),
            "holds": case["holds"],
        }
        payloads.append(payload)
    if inputs.cm_replay or reviewed_subset:
        # Selected proposals contain no report references. Every explicit
        # generic input remains evidence. Only a complete request can identify
        # pinned report pairs for exclusion from the final evidence union.
        generic = (
            review["inputs"]
            if selected_inspection
            else _integrated_request_inputs(inputs, review, case_key)
        )
        inputs.cm_required_inputs.update(generic)
    return inputs, review, payloads, records, inventory, len(occurrences), len(rows)


def inspect_candidates(root, review_path):
    """Prepare exact native review targets and hashes, without an approval verdict."""
    return _inspection_result(_prepare(root, review_path))


def inspect_selected_candidates(root, review_path):
    """Inspect proposed cases in original coordinates against the complete source inputs."""
    return _inspection_result(_prepare(root, review_path, selected_inspection=True))


def _inspection_result(prepared):
    inputs, review, payloads, _, _, occurrence_count, source_count = prepared
    targets = [
        {
            "target_id": "source-" + str(payload["source_position"]),
            "path": payload["source_path"],
            "kind": "snapshot_row",
            "label": payload["source_id"],
            "selector": source_selector(payload["source_position"], payload["source_id"]),
            "semantic_digest": {
                "algorithm": ALGORITHM,
                "sha256": payload_sha256(payload),
                "description": PAYLOAD_DESCRIPTION,
            },
            "owner_paths": [
                {
                    "repository": REPOSITORY,
                    "path": payload["owner_record"] or payload["source_path"],
                    "role": "proposed source identity owner",
                }
            ],
        }
        for payload in payloads
    ]
    inputs.recheck()
    result = {
        "status": "inspection_only",
        "targets": targets,
        "payloads": payloads,
        "inputs": {
            name: digest
            for name, digest in inputs.hashes.items()
            if name in inputs.cm_required_inputs
            or name in review["record_inputs"]
            or name in review["ledger_inputs"]
            or name in {review["source"]["nodes"], review["source"]["occurrences"]}
        },
    }
    if "inspection_cases" in review:
        result.update(
            status="selected_inspection_only",
            selected_git_revision=inputs.git_head,
            scope={
                "source_entities": source_count,
                "source_occurrences": occurrence_count,
                "selected_cases": len(payloads),
            },
        )
    return result


def _load(root, review_path, *, reviewed_subset=False):
    inputs, review, payloads, records, inventory, occurrence_count, source_count = _prepare(
        root, review_path, reviewed_subset=reviewed_subset
    )
    _require_capture().bind(inputs)
    native = _native(inputs)
    results = []
    source = review["source"]
    case_key = "reviewed_cases" if reviewed_subset else "cases"
    for payload, case in zip(payloads, review[case_key], strict=True):
        owner, identifier = payload["owner_record"], payload["source_id"]
        record = records[owner] if owner else {}
        required = {
            **inputs.cm_required_inputs,
            source["nodes"]: source["nodes_sha256"],
            source["occurrences"]: source["occurrences_sha256"],
            **review["ledger_inputs"],
        }
        if owner:
            required[owner] = review["record_inputs"][owner]
        primary = _assessment(inputs, native, case["primary"], payload, required)
        skeptic = _assessment(inputs, native, case["skeptic"], payload, required)
        _require(
            primary["reviewer"]["identity"] != skeptic["reviewer"]["identity"]
            and case["primary"]["path"] != case["skeptic"]["path"]
            and skeptic["reviewer"]["independence"] == "independent",
            "requires a distinct independent skeptical reviewer",
        )
        supported = primary["supported"] and skeptic["supported"]
        _require(
            not supported
            or (
                owner
                and not case["holds"]
                and record.get("mapping_status") in {"MAPPED", "UNMAPPED"}
            ),
            "held/ambiguous/rejected/ownerless source identity cannot be supported",
        )
        prefix, local = identifier.split(":", 1)
        _require(
            not supported or expand_mim(record["mim_id"]) != source["curie_map"][prefix] + local,
            "source identity self-loop refused",
        )
        results.append(
            {
                "payload": payload,
                "payload_sha256": payload_sha256(payload),
                "disposition": "SUPPORTED" if supported else "WITHHOLD",
                "primary": primary,
                "skeptic": skeptic,
                "binding": {
                    "subject_id": identifier,
                    "subject_label": payload["source_row"][source["label_column"]],
                    "predicate_id": "skos:exactMatch",
                    "object_id": record.get("mim_id", ""),
                    "object_label": record.get("preferred_term", ""),
                    "mapping_justification": "semapv:ManualMappingCuration",
                    "comment": "Candidate only; payload sha256="
                    + payload_sha256(payload)
                    + "; primary="
                    + case["primary"]["path"]
                    + "; skeptic="
                    + case["skeptic"]["path"],
                },
            }
        )
    products, external_manifest = _external_products(inputs, review["external_review"], records)
    _require(inventory == _inventory(inputs.root), "record inventory changed")
    inputs.recheck()
    return inputs, review, results, products, external_manifest, occurrence_count, source_count


def _external_proof(inputs, ref):
    """Capture the full external evidence used by the partition and the native reports."""
    _keys(ref, {"path", "sha256"})
    inputs.read(ref["path"], ref["sha256"])
    review_path = inputs.root / ref["path"]
    policy = inputs.root / WITHDRAWAL_POLICY
    current_release = (
        ref["path"] == release.MAPPING_REVIEW or policy.exists() or policy.is_symlink()
    )
    if current_release:
        _require(
            ref["path"] == release.MAPPING_REVIEW,
            "withdrawal policy requires canonical release review",
        )
        loaded = release.load_release_review(inputs.root, review_path)
        _require(loaded["review_sha256"] == ref["sha256"], "frozen external review pin differs")
    else:
        committed_policy = subprocess.check_output(
            ["git", "ls-tree", "--name-only", inputs.git_head, "--", WITHDRAWAL_POLICY],
            cwd=inputs.root,
            timeout=30,
        )
        _require(not committed_policy, "selected revision requires the release withdrawal policy")
        inputs.absent.add(policy)
        loaded = external.load_review(inputs.root, review_path)
    _require(
        loaded["review"]["source_sssom"] == EXTERNAL_SOURCE,
        "external review must cover the current root canonical SSSOM",
    )
    evidence = {ref["path"]: ref["sha256"]}
    for path, digest in loaded["input_snapshot"].items():
        name = path.relative_to(inputs.root).as_posix()
        inputs.read(name, digest)
        evidence[name] = digest
    return loaded, current_release, evidence


def _external_products(inputs, ref, records):
    loaded, current_release, _ = inputs.cm_external_proof or _external_proof(inputs, ref)
    _require(
        all(
            row["subject_id"] in {record["mim_id"] for record in records.values()}
            for row in loaded["rows"]
        ),
        "external mappings must use current permanent subjects",
    )
    _require(
        all(row["subject_id"] != row["object_id"] for row in loaded["rows"]),
        "external self-loop refused",
    )
    return release.products(loaded) if current_release else external._products(loaded)


def expected_products(root, review_path, *, _generation_receipt=None):
    """Reconstruct all candidate bytes from current sources and native reviews."""
    return _products(
        root, review_path, reviewed_subset=False, generation_receipt=_generation_receipt
    )


def _products(root, review_path, *, reviewed_subset, generation_receipt=None):
    inputs, review, cases, external_products, external_manifest, occurrence_count, source_count = (
        _load(root, review_path, reviewed_subset=reviewed_subset)
    )
    cm_proof = culturemech_replay.replay(inputs.cm_replay) if inputs.cm_replay else None
    products = {"external-" + name: raw for name, raw in external_products.items()}
    for status, name in (
        ("SUPPORTED", "source-bindings.sssom.tsv"),
        ("WITHHOLD", "withheld-source-bindings.sssom.tsv"),
    ):
        metadata = {
            "mapping_set_id": "urn:sha256:" + payload_sha256(review) + ":" + status.lower(),
            "mapping_set_description": "Candidate source identity, "
            + status
            + "; no production permission. Exact native decisions in source-decisions.json.",
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "predicate_semantics": "skos",
            "curie_map": {
                **review["source"]["curie_map"],
                "MIM": MIM_PREFIX,
                "skos": "http://www.w3.org/2004/02/skos/core#",
                "semapv": "https://w3id.org/semapv/vocab/",
            },
        }
        header = "".join(
            "# " + line + "\n"
            for line in external.yaml.safe_dump(metadata, sort_keys=False).splitlines()
        ).encode()
        products[name] = header + external._tsv(
            SOURCE_FIELDS,
            [
                case["binding"]
                for case in cases
                if case["disposition"] == status and case["payload"]["owner_record"] is not None
            ],
        )
    products["source-decisions.json"] = _json(cases)
    producer = (
        _require_capture().receipt(inputs)
        if generation_receipt is None
        else _require_capture().validate_receipt(generation_receipt, inputs)
    )
    products["producer.json"] = _json(producer)
    counts = {
        "source_entities": len(cases),
        "source_occurrences": occurrence_count,
        "supported": sum(case["disposition"] == "SUPPORTED" for case in cases),
        "withheld": sum(case["disposition"] == "WITHHOLD" for case in cases),
        "withheld_without_owner": sum(case["payload"]["owner_record"] is None for case in cases),
    }
    manifest = {
        "schema_version": 1,
        "required_capabilities": _source_capabilities(inputs, cm_proof),
        "semantic_status": "REVIEWED_CANDIDATE_ONLY",
        "production_authorized": False,
        "curie_map": {"MIM": MIM_PREFIX, "MIM.ingredient": MIM_PREFIX},
        "counts": counts,
        "external_counts": external_manifest["counts"],
        "producer": {
            "receipt": "producer.json",
            "source_sha256": producer["source_sha256"],
            "selected_context": producer["selected_context"],
        },
        "inputs": inputs.hashes,
        "files": {name: _sha(raw) for name, raw in products.items()},
    }
    if cm_proof is not None:
        manifest["culturemech_intake_replay"] = cm_proof
    if reviewed_subset:
        reviewed_occurrences = sum(len(case["payload"]["occurrences"]) for case in cases)
        counts["source_occurrences"] = reviewed_occurrences
        manifest["required_capabilities"].append(SUBSET_CAPABILITY)
        manifest["semantic_status"] = "REVIEWED_SUBSET_CANDIDATE_ONLY"
        manifest["coverage"] = {
            "source_entities": source_count,
            "source_occurrences": occurrence_count,
            "reviewed_positions": [case["payload"]["source_position"] for case in cases],
            "reviewed_entities": len(cases),
            "reviewed_occurrences": reviewed_occurrences,
            "unreviewed_entities": source_count - len(cases),
            "unreviewed_occurrences": occurrence_count - reviewed_occurrences,
        }
    products["manifest.json"] = _json(manifest)
    if inputs.cm_replay:
        _require(
            sorted(review["record_inputs"]) == _inventory(inputs.root),
            "record inventory changed during integration export",
        )
        inputs.cm_replay.recheck()
    else:
        inputs.recheck()
    return products, manifest


def validate_candidate(root, review_path, output):
    return _validate_candidate(root, review_path, output, reviewed_subset=False)


def validate_reviewed_subset(root, review_path, output):
    """Rebuild a reviewed subset against the original full input and compare every file."""
    return _validate_candidate(root, review_path, output, reviewed_subset=True)


def _validate_candidate(root, review_path, output, *, reviewed_subset):
    output = Path(output)
    _require(
        not output.is_symlink() and not (output / "producer.json").is_symlink(),
        "symlink output refused",
    )
    receipt = external._json_bytes((output / "producer.json").read_bytes(), "producer.json")
    products, manifest = _products(
        root, review_path, reviewed_subset=reviewed_subset, generation_receipt=receipt
    )
    _require(
        not output.is_symlink() and {path.name for path in output.iterdir()} == set(products),
        "unexpected output inventory",
    )
    for name, raw in products.items():
        path = output / name
        _require(
            not path.is_symlink() and path.is_file() and path.read_bytes() == raw,
            "candidate bytes differ: " + name,
        )
    validate_sssom_partitions(output, manifest)
    return manifest


def validate_sssom_partitions(output, manifest):
    """Use the maintained SSSOM parser/schema and reject silent row loss."""
    from collections import Counter

    from sssom.parsers import parse_sssom_table, to_mapping_set_document
    from sssom.validators import validate_json_schema

    for name, count in (
        ("source-bindings.sssom.tsv", manifest["counts"]["supported"]),
        (
            "withheld-source-bindings.sssom.tsv",
            manifest["counts"]["withheld"] - manifest["counts"]["withheld_without_owner"],
        ),
        ("external-ingredient_mappings.sssom.tsv", manifest["external_counts"]["supported"]),
        ("external-withheld_mappings.sssom.tsv", manifest["external_counts"]["withhold"]),
    ):
        path = Path(output) / name
        rows = _sssom_rows(path.read_bytes())
        native = parse_sssom_table(path, strict=True)
        _require(
            len(rows)
            == len(native.df)
            == len(to_mapping_set_document(native).mapping_set.mappings or [])
            == count,
            "SSSOM parser changed source identity row count",
        )
        keys = ("subject_id", "predicate_id", "object_id")
        _require(
            Counter(tuple(row[key] for key in keys) for row in rows)
            == Counter(tuple(row[key] for key in keys) for row in native.df.to_dict("records")),
            "SSSOM parser changed source identities",
        )
        validate_json_schema(native, fail_on_error=True)


def export_candidate(root, review_path, output):
    """Create one immutable candidate directory; never replace existing output."""
    return _export_candidate(root, review_path, output, reviewed_subset=False)


def export_reviewed_subset(root, review_path, output):
    """Export only the explicitly paired decisions, in their original coordinates."""
    return _export_candidate(root, review_path, output, reviewed_subset=True)


def _export_candidate(root, review_path, output, *, reviewed_subset):
    validate = validate_reviewed_subset if reviewed_subset else validate_candidate
    output = Path(output).absolute()
    _require(
        not any(path.is_symlink() for path in (output, *output.parents)), "symlink output refused"
    )
    _require(not output.exists(), "candidate output already exists")
    products, manifest = _products(root, review_path, reviewed_subset=reviewed_subset)
    _require(
        not any(
            (Path(root) / name).resolve().is_relative_to(output) for name in manifest["inputs"]
        ),
        "output overlaps an input",
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".source-candidate-", dir=output.parent) as temporary:
        stage = Path(temporary) / "candidate"
        stage.mkdir()
        for name, raw in products.items():
            (stage / name).write_bytes(raw)
        validate(root, review_path, stage)
        # mkdir is the reservation: a competing writer cannot be overwritten.
        # This is a validated immutable candidate, not an atomic live promotion.
        output.mkdir()
        try:
            for name in [name for name in products if name != "manifest.json"] + ["manifest.json"]:
                with (output / name).open("xb") as stream:
                    stream.write((stage / name).read_bytes())
            return validate(root, review_path, output)
        except BaseException as exc:
            # Keep diagnostic bytes; the additional failure marker makes exact
            # inventory verification fail even if a manifest was already written.
            with (output / "FAILED.json").open("xb") as stream:
                stream.write(
                    _json(
                        {
                            "status": "FAILED_INCOMPLETE_CANDIDATE",
                            "error_type": type(exc).__name__,
                            "message": str(exc),
                        }
                    )
                )
            raise


def consumer_claims(root, review_path, output, *, capabilities):
    """Validated candidate assertions; never infer ontology identity or subclass."""
    _require(CAPABILITY in capabilities, "consumer lacks required capability")
    manifest = validate_candidate(root, review_path, output)
    _require(
        set(manifest["required_capabilities"]) <= set(capabilities),
        "consumer lacks required integration capability",
    )
    cases = json.loads((Path(output) / "source-decisions.json").read_bytes())
    claims = []
    for case in cases:
        if case["disposition"] == "SUPPORTED":
            row = case["binding"]
            claims.append(
                {
                    **row,
                    "object_id": graph_id(row["object_id"]),
                    "original_subject_id": row["subject_id"],
                    "original_object_id": row["object_id"],
                    "scope": "candidate_source_identity",
                    "payload_sha256": case["payload_sha256"],
                }
            )
    return claims


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--validate-only", action="store_true")
    mode.add_argument("--export-reviewed-subset", action="store_true")
    mode.add_argument("--validate-reviewed-subset", action="store_true")
    mode.add_argument("--inspect", action="store_true")
    mode.add_argument(
        "--inspect-selected",
        action="store_true",
        help="inspect only the listed original source positions",
    )
    args = parser.parse_args()
    if args.inspect or args.inspect_selected:
        if args.inspect_selected and args.output is not None:
            parser.error("--inspect-selected writes to stdout; omit --output")
        inspect = inspect_selected_candidates if args.inspect_selected else inspect_candidates
        print(json.dumps(inspect(args.root, args.review), sort_keys=True))
        return
    if args.output is None:
        parser.error("--output is required for export/validation")
    if args.export_reviewed_subset or args.validate_reviewed_subset:
        operation = (
            validate_reviewed_subset if args.validate_reviewed_subset else export_reviewed_subset
        )
    else:
        operation = validate_candidate if args.validate_only else export_candidate
    print(json.dumps(operation(args.root, args.review, args.output), sort_keys=True))


if not globals().get("_SOURCE_BINDINGS_CAPTURED", False):
    # Compile an isolated implementation and its complete bounded MIM closure
    # from the bytes we retain. Import-time hashing of cached public modules is
    # not evidence of their executed source (#1195, #1305).
    import sys as _sys
    import uuid as _uuid

    _origin_root = Path(__file__).absolute().parents[3]
    _loader_path = _origin_root / "src/mediaingredientmech/export/source_producer.py"
    if any(path.is_symlink() for path in (_loader_path, *_loader_path.parents)):
        raise ValueError("Aliased producer loader")
    _loader_raw = _loader_path.read_bytes()
    _loader: Any = types.ModuleType("_mim_source_loader_" + _uuid.uuid4().hex)
    _loader.__file__ = str(_loader_path)
    _sys.modules[_loader.__name__] = _loader
    exec(compile(_loader_raw, str(_loader_path), "exec"), _loader.__dict__)
    # Companion and adoption proofs pin the shared loader. Configure only this
    # private instance with the source candidate's independently captured modules.
    _loader.MODULES = tuple(
        path.removeprefix("src/").removesuffix(".py").replace("/", ".")
        for path in PRODUCER_PATHS
        if path.endswith(".py") and path != _loader.LOADER
    )
    _loader.AUXILIARY = (*_loader.AUXILIARY, *PRODUCER_RESOURCES)
    _capture, _implementation = _loader.captured_native_modules(_origin_root, _loader_raw)
    for _name, _value in _implementation.__dict__.items():
        if not _name.startswith("__"):
            globals()[_name] = _value
    if __name__ == "__main__":
        main()
