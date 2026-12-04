"""Conservative current projection of proved historical SSSOM approvals.

No current edit can create approval. Missing/changed owners and assertions are
withheld; removed source rows remain explicit historical withdrawals in the
manifest, not reinserted into the current table. New records without source rows
are recorded as unreviewed inventory changes, never fabricated mappings.
"""

from __future__ import annotations

import csv
import io
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.stable_ids import parse_registry
from mediaingredientmech.validation.frozen_release_proof import REVISION


def raw_rows(raw: bytes) -> list[str]:
    lines = raw.decode().splitlines(keepends=True)
    while lines and lines[0].startswith("#"):
        lines.pop(0)
    reader = csv.reader(io.StringIO("".join(lines)), delimiter="\t", strict=True)
    next(reader)
    start = reader.line_num
    result = []
    for row in reader:
        if row:
            result.append(ip.sha("".join(lines[start : reader.line_num]).encode()))
        start = reader.line_num
    return result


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
    ledger = {n: ip.safe_path(root, n).read_bytes() for n in (ip.REGISTRY, ip.LIFECYCLE)}
    capture = CurrentCapture(
        root, names, {**hashes, ip.SOURCE: ip.sha(raw), **{n: ip.sha(b) for n, b in ledger.items()}}
    )
    frozen_root = historical["review_path"].parents[2]
    before_raw = (frozen_root / ip.SOURCE).read_bytes()
    original_registry = parse_registry(
        (frozen_root / ip.REGISTRY).read_bytes(), (frozen_root / ip.LIFECYCLE).read_bytes()
    )
    before_mints = {m.mim_id: m for m in original_registry.entries}
    try:
        current_registry = parse_registry(ledger[ip.REGISTRY], ledger[ip.LIFECYCLE])
        current_mints = {m.mim_id: m for m in current_registry.entries}
        states = current_registry.states
    except ValueError:
        current_mints, states = {}, {}
    before_hashes = raw_rows(before_raw)
    current_hashes = raw_rows(raw)
    require(
        len(before_hashes) == len(historical["rows"]) and len(current_hashes) == len(rows),
        "SSSOM row capture differs",
    )
    old = {native.row_sha256(row): i for i, row in enumerate(historical["rows"])}
    current_counts = Counter(native.row_sha256(row) for row in rows)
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
    context_same = (
        fields == historical["fields"]
        and metadata.get("curie_map") == historical["metadata"].get("curie_map")
        and metadata.get("predicate_semantics") == historical["metadata"].get("predicate_semantics")
    )
    decisions = []
    row_changes = []
    owner_hashes = dict(historical["review"]["record_inputs"])
    for position, row in enumerate(rows, 1):
        digest = native.row_sha256(row)
        index = old.get(digest)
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
            if current_counts[digest] != 1:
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
            and row["predicate_id"] in {"skos:broadMatch", "skos:narrowMatch"}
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
        if native.row_sha256(row) not in current_counts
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
