"""Conservative current projection of proved historical SSSOM approvals.

No current edit can create approval. Missing/changed owners and assertions are
withheld; removed source rows remain explicit historical withdrawals in the
manifest, not reinserted into the current table. New records without source rows
are recorded as unreviewed inventory changes, never fabricated mappings.
"""

from __future__ import annotations

import csv
import io
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.stable_ids import parse_registry
from mediaingredientmech.validation.frozen_release_proof import REVISION

# Only these exact inherited rows have the corrections below (#902). Keep the
# frozen reasons verbatim after the note, including the remaining concerns.
_RECEIPT_NOTES = {
    "3bba8f8a074aa70b2dbce52fa90ce949f7a3b7efff95545cb4d0082a54010316": (
        "The NCIT row now uses skos:exactMatch and the local registry rows were removed. "
        "The mapping review remains open. Archived wording before receipt 11 "
        "(review-record-issues-20261003)"
    ),
    "0ee8daae289d50ad95061941e70d59be2a809323e588ff5b1cda85a84dae10d0": (
        "The 5% (w/v) token was removed. The no-water aliases and the AMINO_ACID_SOURCE role "
        "remain unresolved. Archived wording before receipt 13 (issue878-hydrate-contradictions)"
    ),
    "8a6adc528467bfba376dc5f3a53d8daf5bd5da6daa0fb8c72a989f376c325432": (
        "The MgSO4·H2O token and its cross-record baseline entry were removed. The related-form "
        "aliases remain unresolved. Archived wording before receipt 13 (issue878-hydrate-contradictions)"
    ),
    "ed6111485d33cd0498e87687b4e0b2747ac7c57d4d226c541f4cfc55dc30998e": (
        "The label 'sodium sulfate, anhydrous' was removed. The roles remain unsupported. "
        "Archived wording before receipt 13 (issue878-hydrate-contradictions)"
    ),
}


def raw_cells(record: str) -> tuple[list[str], str]:
    """Retain literal CSV quoting/whitespace while projecting unused columns away."""
    ending = "\r\n" if record.endswith("\r\n") else "\n" if record.endswith("\n") else ""
    body = record[: -len(ending)] if ending else record
    cells, start, index, quoted = [], 0, 0, False
    while index < len(body):
        char = body[index]
        if char == '"' and (quoted or index == start):
            if quoted and index + 1 < len(body) and body[index + 1] == '"':
                index += 2
                continue
            quoted = not quoted
        elif char == "\t" and not quoted:
            cells.append(body[start:index])
            start = index + 1
        index += 1
    cells.append(body[start:])
    return cells, ending


def raw_rows(raw: bytes, projected_fields: list[str]) -> list[str]:
    lines = raw.decode().splitlines(keepends=True)
    while lines and lines[0].startswith("#"):
        lines.pop(0)
    reader = csv.reader(io.StringIO("".join(lines)), delimiter="\t", strict=True)
    fields = next(reader)
    start = reader.line_num
    result = []
    for row in reader:
        if row:
            cells, ending = raw_cells("".join(lines[start : reader.line_num]))
            require(len(cells) == len(fields), "SSSOM raw field capture differs")
            by_name = dict(zip(fields, cells, strict=True))
            result.append(
                ip.sha(("\t".join(by_name.get(f, "") for f in projected_fields) + ending).encode())
            )
        start = reader.line_num
    return result


def assertion_key(row: dict) -> str:
    """Empty optional columns carry no assertion; every populated value remains bound."""
    return native.row_sha256({key: value for key, value in row.items() if value != ""})


def row_context(row: dict, metadata: dict) -> dict:
    values = {
        key: row.get(key) or metadata.get(key)
        for key in ("license", "subject_source", "object_type", "subject_type", "predicate_type")
    }
    definitions = metadata.get("extension_definitions", [])
    require(isinstance(definitions, list), "unreadable SSSOM extension definitions")
    extensions = {}
    seen = set()
    for entry in definitions:
        require(
            isinstance(entry, dict) and isinstance(entry.get("slot_name"), str),
            "unreadable SSSOM extension definition",
        )
        slot = entry["slot_name"]
        require(slot not in seen, "duplicate SSSOM extension definition")
        seen.add(slot)
        if row.get(slot):
            extensions[slot] = entry
    context_text = str([*row.values(), *values.values(), extensions])
    prefixes = set(re.findall(r"(?<![\w])([A-Za-z][A-Za-z0-9._-]*):", context_text))
    curies = metadata.get("curie_map")
    require(isinstance(curies, dict), "unreadable SSSOM prefix map")
    assert isinstance(curies, dict)
    return {
        "defaults": values,
        "extensions": extensions,
        "prefixes": {p: curies.get(p) for p in sorted(prefixes)},
        "predicate_semantics": metadata.get("predicate_semantics"),
    }


@dataclass
class CurrentCapture:
    root: Path
    records: tuple[str, ...]
    hashes: dict[str, str]

    def verify(self) -> None:
        require(
            tuple(ip.record_paths(self.root)) == self.records,
            "current record inventory changed during export",
        )
        for name, digest in self.hashes.items():
            require(
                ip.sha(ip.safe_path(self.root, name).read_bytes()) == digest,
                "current input changed during export: " + name,
            )


def select_current(root: Path, historical: dict) -> dict:
    root = root.resolve()
    names = tuple(ip.record_paths(root))
    records = {name: ip.safe_path(root, name).read_bytes() for name in names}
    raw = ip.safe_path(root, ip.SOURCE).read_bytes()
    metadata, fields, rows = native.read_sssom(root / ip.SOURCE, content=raw)
    hashes = {name: ip.sha(content) for name, content in records.items()}
    ledger = {
        n: ip.safe_path(root, n).read_bytes()
        for n in (ip.REGISTRY, ip.LIFECYCLE, "MAPPING_SEMANTICS.md")
    }
    capture = CurrentCapture(
        root, names, {**hashes, ip.SOURCE: ip.sha(raw), **{n: ip.sha(b) for n, b in ledger.items()}}
    )
    frozen_root = historical["review_path"].parents[2]
    before_raw = (frozen_root / ip.SOURCE).read_bytes()
    original_registry = parse_registry(
        (frozen_root / ip.REGISTRY).read_bytes(), (frozen_root / ip.LIFECYCLE).read_bytes()
    )
    before_mints = {m.mim_id: m for m in original_registry.entries}
    # An unreadable identity registry is an error, never a successful empty set.
    current_registry = parse_registry(ledger[ip.REGISTRY], ledger[ip.LIFECYCLE])
    current_mints = {m.mim_id: m for m in current_registry.entries}
    states = current_registry.states
    before_hashes = raw_rows(before_raw, historical["fields"])
    current_hashes = raw_rows(raw, historical["fields"])
    require(
        len(before_hashes) == len(historical["rows"]) and len(current_hashes) == len(rows),
        "SSSOM row capture differs",
    )
    old = {assertion_key(row): i for i, row in enumerate(historical["rows"])}
    current_counts = Counter(assertion_key(row) for row in rows)
    owner_ids: dict[str, list[str]] = defaultdict(list)
    for name, content in records.items():
        try:
            value = native.yaml.load(content, Loader=ip.UniqueRecordLoader)
        except (ValueError, native.yaml.YAMLError):
            continue  # malformed current records get no inherited identity authority
        if isinstance(value, dict) and isinstance(value.get("mim_id"), str):
            owner_ids[value["mim_id"]].append(name)
    historical_records = ip.document((frozen_root / ip.MANIFEST).read_bytes())["records"]
    before_records = {r["path"]: r["after_sha256"] for r in historical_records}
    changes = [
        {
            "owner_record": name,
            "before_sha256": before_records.get(name),
            "current_sha256": hashes.get(name),
            "disposition": "WITHHOLD",
            "reason": (
                "record_added"
                if name not in before_records
                else "record_removed" if name not in hashes else "owner_bytes_changed"
            ),
        }
        for name in sorted(set(before_records) | set(hashes))
        if before_records.get(name) != hashes.get(name)
    ]
    semantics_same = (
        ledger["MAPPING_SEMANTICS.md"] == (frozen_root / "MAPPING_SEMANTICS.md").read_bytes()
    )
    decisions = []
    row_changes = []
    owner_hashes = dict(historical["review"]["record_inputs"])
    for position, row in enumerate(rows, 1):
        digest = native.row_sha256(row)
        key = assertion_key(row)
        index = old.get(key)
        context_same = semantics_same and row_context(row, metadata) == row_context(
            row, historical["metadata"]
        )
        candidates = owner_ids.get(row["subject_id"], [])
        owner = candidates[0] if len(candidates) == 1 else ""
        if index is None:
            decision: dict[str, Any] = {
                "owner_record": owner,
                "disposition": "WITHHOLD",
                "review_reason": "new_or_changed_row: no inherited scientific approval",
                "review_evidence": ip.MAPPING_REVIEW,
                "evidence_key": "",
            }
        else:
            decision = dict(historical["decisions"][index])
            owner = decision["owner_record"]
            reasons = []
            if owner not in hashes:
                reasons.append("record_removed")
            elif hashes[owner] != before_records[owner]:
                reasons.append("owner_bytes_changed")
            if candidates != [owner]:
                reasons.append("owner_identity_missing_or_ambiguous")
            subject = row["subject_id"]
            if states.get(subject) != ("active", "") or current_mints.get(
                subject
            ) != before_mints.get(subject):
                reasons.append("stable_identity_registry_changed")
            if current_hashes[position - 1] != before_hashes[index]:
                reasons.append("row_bytes_changed")
            if current_counts[key] != 1:
                reasons.append("duplicate_current_row")
            if not context_same:
                reasons.append("row_semantic_context_changed")
            if reasons:
                decision.update(
                    disposition="WITHHOLD",
                    review_reason="; ".join(reasons)
                    + "; prior disposition: "
                    + decision["disposition"],
                    review_evidence=ip.MAPPING_REVIEW,
                    evidence_key=str(index + 1),
                )
            elif decision["disposition"] == "WITHHOLD" and digest in _RECEIPT_NOTES:
                decision["review_reason"] = (
                    f"{_RECEIPT_NOTES[digest]} — {decision['review_reason']}"
                )
        if not context_same:
            decision.update(disposition="WITHHOLD")
        decision.update(source_position=position, row_sha256=digest)
        owner_hashes[owner] = hashes.get(owner, "")
        decisions.append(decision)
        if (
            index is None
            or decision["disposition"] != historical["decisions"][index]["disposition"]
        ):
            row_changes.append(
                {
                    "source_position": position,
                    "row_sha256": digest,
                    "owner_record": owner,
                    "disposition": "WITHHOLD",
                    "reason": decision["review_reason"],
                }
            )
    identities = {
        r["subject_id"]
        for r, d in zip(rows, decisions, strict=True)
        if d["disposition"] == "SUPPORTED"
        and r["predicate_id"] == "skos:exactMatch"
        and r["object_id"].startswith(("kgmicrobe.compound:", "kgmicrobe.ingredient:"))
    }
    for row, decision in zip(rows, decisions, strict=True):
        if (
            decision["disposition"] == "SUPPORTED"
            and row["predicate_id"] in {"skos:narrowMatch", "skos:broadMatch"}
            and row["subject_id"] not in identities
        ):
            decision.update(
                disposition="WITHHOLD", review_reason="required_local_identity_withheld"
            )
            row_changes.append(
                {
                    k: decision[k]
                    for k in (
                        "source_position",
                        "row_sha256",
                        "owner_record",
                        "disposition",
                        "review_reason",
                    )
                }
            )
    retired = [
        {
            "historical_source_position": i + 1,
            "row": row,
            "owner_record": historical["decisions"][i]["owner_record"],
            "row_sha256": native.row_sha256(row),
            "disposition": "WITHHOLD",
            "reason": "row_removed_or_replaced_in_current_source",
        }
        for i, row in enumerate(historical["rows"])
        if assertion_key(row) not in current_counts
    ]
    review = dict(historical["review"], source_sha256=ip.sha(raw), record_inputs=owner_hashes)
    result = dict(
        historical,
        rows=rows,
        fields=fields,
        metadata=metadata,
        decisions=decisions,
        review=review,
        permanent_identity=capture,
        input_snapshot={
            **historical["input_snapshot"],
            **{ip.safe_path(root, n): d for n, d in capture.hashes.items()},
        },
    )
    result["current_selection"] = {
        "kind": "mim-historical-approval-current-withdrawal/v1",
        "frozen_commit": REVISION,
        "frozen_source_sha256": historical["review"]["source_sha256"],
        "current_source_sha256": ip.sha(raw),
        "record_changes": changes,
        "row_changes": row_changes,
        "retired_rows": retired,
        "scientific_approval_added": False,
    }
    native._check_snapshot(result)
    return result
