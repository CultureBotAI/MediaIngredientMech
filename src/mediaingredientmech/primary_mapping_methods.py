"""Apply an explicitly bounded correction to an exact generated primary SSSOM row.

The stable generator supplies its captured input bytes and the native structured
review parser. This operation grants no release disposition.
"""

import hashlib
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from typing import NamedTuple

import yaml

REPOSITORY = "CultureBotAI/MediaIngredientMech"
SCHEMA = "schema/record_review.yaml"
FIELDS = frozenset(
    "subject_id subject_label predicate_id object_id object_label object_source "
    "mapping_justification source mapping_date confidence comment other validation_method".split()
)
ROLES = {
    "owner": r"data/ingredients/mapped/[^/]+\.yaml",
    "proposal": r"reports/(?:[^/]+/)*[^/]+\.json",
    "primary": r"reviews/structured/[^/]+/review\.yaml",
    "skeptic": r"reviews/structured/[^/]+/review\.yaml",
}
METHOD_SCOPE = "mapping_method"
COMMENT_SCOPE = "chemical_scope_comment"
UNSCORED_COMMENT_SCOPE = "chemical_scope_comment_without_confidence"


class ReviewedPrimary(NamedTuple):
    owner_path: str
    generated_sha256: str
    reviewed_items: tuple[tuple[str, str], ...]
    correction_scope: str = METHOD_SCOPE

    @property
    def reviewed_row(self):
        """Return an independent row for the generator without exposing the approved payload."""
        return dict(self.reviewed_items)


def _require(condition, message):
    if not condition:
        raise ValueError(f"Reviewed primary mapping: {message}")


def _unique(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, f"duplicate JSON property {key}")
        result[key] = value
    return result


def _digest(value):
    return hashlib.sha256(value).hexdigest()


def _row_digest(row):
    return _digest(
        json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    )


def _sha(value):
    return isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value)


def _entries(index_bytes):
    index = json.loads(index_bytes, object_pairs_hook=_unique)
    _require(
        isinstance(index, dict)
        and set(index) == {"schema_version", "entries"}
        and type(index["schema_version"]) is int
        and index["schema_version"] in (1, 2, 3)
        and isinstance(index["entries"], list),
        "invalid index",
    )
    seen = set()
    fields = {"subject_id", "generated_row_sha256", *ROLES}
    scopes = (METHOD_SCOPE, COMMENT_SCOPE)
    if index["schema_version"] >= 2:
        fields.add("correction_scope")
    if index["schema_version"] == 3:
        scopes += (UNSCORED_COMMENT_SCOPE,)
    for item in index["entries"]:
        _require(
            isinstance(item, dict) and set(item) == fields,
            "incomplete index entry",
        )
        _require(
            item.get("correction_scope", METHOD_SCOPE) in scopes,
            "unknown correction scope",
        )
        subject = item["subject_id"]
        _require(
            isinstance(subject, str)
            and re.fullmatch(r"MIM:[0-9]{7}", subject)
            and subject not in seen
            and _sha(item["generated_row_sha256"]),
            "invalid or repeated owner",
        )
        seen.add(subject)
        for role, pattern in ROLES.items():
            ref = item[role]
            paired = role in {"primary", "skeptic"}
            ref_fields = {"path", "sha256", "markdown_sha256"} if paired else {"path", "sha256"}
            _require(isinstance(ref, dict) and set(ref) == ref_fields, f"invalid {role} reference")
            path = ref["path"]
            _require(
                isinstance(path, str)
                and re.fullmatch(pattern, path)
                and all(part not in {"", ".", ".."} for part in path.split("/"))
                and not any(ord(char) < 32 or char == "\\" for char in path)
                and all(_sha(ref[key]) for key in ref_fields - {"path"}),
                f"unsafe {role} path or digest",
            )
        _require(item["primary"]["path"] != item["skeptic"]["path"], "review bundles must differ")
    return index["entries"]


def _markdown(ref):
    return str(PurePosixPath(ref["path"]).with_name("review.md"))


def required_inputs(index_bytes):
    """Enumerate only repository-relative inputs, before the generator freezes them."""
    paths = set()
    for item in _entries(index_bytes):
        paths.add(SCHEMA)
        paths.update(item[role]["path"] for role in ROLES)
        paths.update(_markdown(item[role]) for role in ("primary", "skeptic"))
    return paths


def _verified(captured, path, sha256):
    raw = captured.get(path)
    _require(isinstance(raw, bytes) and _digest(raw) == sha256, f"missing or changed input {path}")
    return raw


def _reviewer(report, role, item, row_hash):
    owner, proposal = item["owner"], item["proposal"]
    _require(
        report["repository"] == REPOSITORY
        and report["completion"] == "completed"
        and report["scientific_review"] is True
        and report["verdict"] in {"pass", "pass_with_limitations"},
        f"{role} lacks a passing completed scientific assessment",
    )
    inputs = {ref["path"]: ref["sha256"] for ref in report["source"]["inputs"]}
    _require(
        all(inputs.get(ref["path"]) == ref["sha256"] for ref in (owner, proposal)),
        f"{role} reviewed different input bytes",
    )
    matches = [
        target
        for target in report["targets"]
        if target["kind"] == "snapshot_row"
        and target["path"] == proposal["path"]
        and target.get("semantic_digest", {}).get("algorithm") == "sha256"
        and target["semantic_digest"]["sha256"] == row_hash
        and any(
            maintained.get("repository") == REPOSITORY and maintained.get("path") == owner["path"]
            for maintained in target.get("owner_paths", [])
        )
    ]
    _require(len(matches) == 1, f"{role} lacks the reviewed full-row target and owner")
    target_id = matches[0]["target_id"]
    checks = [
        check
        for check in report["checks"]
        if check["required"] and target_id in check["target_ids"]
    ]
    assessments = [a for a in report["assessments"] if target_id in a["target_ids"]]
    _require(
        target_id in report["scope"]["reviewed_target_ids"]
        and checks
        and all(check["status"] == "passed" for check in checks)
        and {"identity", "provenance"} <= {a["area"] for a in assessments}
        and all(a["outcome"] == "supported" for a in assessments)
        and not any(
            target_id in f["target_ids"] and f["status"] in {"open", "deferred"}
            for f in report["findings"]
        ),
        f"{role} has unresolved scientific checks or findings",
    )
    reviewer = report["reviewer"]
    if role == "skeptic":
        _require(reviewer["independence"] == "independent", "skeptical review is not independent")
    return reviewer["identity"]


def _validate_confidence(value):
    try:
        number = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError("Invalid reviewed confidence") from exc
    _require(number.is_finite() and 0 <= number <= 1, "confidence outside [0,1]")


def _load_entry(item, captured, parse_review_bundle, schema):
    owner_ref, proposal_ref = item["owner"], item["proposal"]
    owner = yaml.safe_load(_verified(captured, owner_ref["path"], owner_ref["sha256"]))
    proposal = json.loads(
        _verified(captured, proposal_ref["path"], proposal_ref["sha256"]), object_pairs_hook=_unique
    )
    scope = item.get("correction_scope", METHOD_SCOPE)
    proposal_scope = proposal.get("correction_scope", METHOD_SCOPE)
    if scope == UNSCORED_COMMENT_SCOPE:
        _require(
            proposal.get("prospective_edit_fields_from_generation") == ["comment", "confidence"],
            "proposal must specify the comment addition and confidence removal",
        )
        proposal_scope = proposal.get("correction_scope", UNSCORED_COMMENT_SCOPE)
    _require(proposal_scope == scope, "proposal correction scope differs")
    row = proposal["proposed_row"]
    _require(
        isinstance(row, dict)
        and set(row) == FIELDS
        and all(isinstance(v, str) for v in row.values()),
        "proposal must contain the complete SSSOM row",
    )
    row_hash = _row_digest(row)
    _require(
        item["generated_row_sha256"] == proposal.get("historical_replacement_sha256"),
        "generated preimage differs from the reviewed proposal",
    )
    _require(
        row_hash == proposal["proposed_row_sha256"]
        and row["subject_id"] == item["subject_id"] == owner["mim_id"]
        and owner["mapping_status"] == "MAPPED"
        and owner["ontology_mapping"]["ontology_id"] == row["object_id"]
        and proposal["owner_sha256"] == owner_ref["sha256"],
        "reviewed row or primary owner differs",
    )
    _require(
        re.fullmatch(r"semapv:[A-Za-z][A-Za-z0-9_]*", row["mapping_justification"]),
        "invalid mapping method",
    )
    if scope == UNSCORED_COMMENT_SCOPE:
        _require(row["confidence"] == "", "reviewed confidence must be empty")
    elif row["confidence"]:
        _validate_confidence(row["confidence"])
    identities = []
    for role in ("primary", "skeptic"):
        ref = item[role]
        report = parse_review_bundle(
            ref["path"],
            _verified(captured, ref["path"], ref["sha256"]),
            _verified(captured, _markdown(ref), ref["markdown_sha256"]),
            schema,
        )
        identities.append(_reviewer(report, role, item, row_hash))
    _require(identities[0] != identities[1], "both scientific assessments have the same reviewer")
    return ReviewedPrimary(
        owner_ref["path"], item["generated_row_sha256"], tuple(row.items()), scope
    )


def load_reviewed(index_bytes, captured, *, parse_review_bundle):
    """Resolve the enrolled assertions from captured bytes using the native parser."""
    entries = _entries(index_bytes)
    if not entries:
        return {}
    _require(isinstance(captured.get(SCHEMA), bytes), "missing native review schema")
    # The canonical native parser accepts a schema path. Provide its captured
    # bytes so the two validations do not reopen a changing worktree file.
    with TemporaryDirectory() as stage:
        schema = Path(stage) / "record_review.yaml"
        schema.write_bytes(captured[SCHEMA])
        return {
            item["subject_id"]: _load_entry(item, captured, parse_review_bundle, schema)
            for item in entries
        }


def propose_chemical_comment(generated_row, comment):
    """Render a comment-only candidate for full-row review, without enrolling it."""
    _require(
        set(generated_row) == FIELDS and all(isinstance(v, str) for v in generated_row.values()),
        "incomplete generated primary row",
    )
    _require(
        generated_row["comment"] == ""
        and isinstance(comment, str)
        and bool(comment.strip())
        and not any(c in comment for c in "\t\r\n"),
        "comment correction requires an empty original and single-line wording",
    )
    return dict(generated_row, comment=comment)


def apply_reviewed(entry, generated_primary_row, owner_relative_path):
    """Require the exact generated input and preserve every field outside the reviewed change."""
    _require(str(owner_relative_path) == entry.owner_path, "generator selected another owner")
    _require(
        _row_digest(generated_primary_row) == entry.generated_sha256,
        "generated primary row differs",
    )
    result = dict(generated_primary_row)
    reviewed = entry.reviewed_row
    if entry.correction_scope in (COMMENT_SCOPE, UNSCORED_COMMENT_SCOPE):
        result = propose_chemical_comment(generated_primary_row, reviewed["comment"])
        if entry.correction_scope == UNSCORED_COMMENT_SCOPE:
            _require(bool(generated_primary_row["confidence"]), "generated confidence is empty")
            _validate_confidence(generated_primary_row["confidence"])
            result["confidence"] = ""
    else:
        _require(entry.correction_scope == METHOD_SCOPE, "unknown correction scope")
        for field in ("mapping_justification", "confidence"):
            result[field] = reviewed[field]
    _require(result == reviewed, "review would change another field")
    return result
