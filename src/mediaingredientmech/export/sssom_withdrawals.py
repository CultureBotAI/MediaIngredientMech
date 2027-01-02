"""Bounded negative-only release decisions after the unchanged #1265 proof.

This changes only standalone release dispositions. It neither rewrites the
canonical table nor changes the inherited mapping/companion/graph proofs.
"""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from mediaingredientmech.identity_projection import MAPPING_REVIEW, document, safe_path, sha

MANIFEST = "conf/sssom-release-withdrawals.json"
RESTORE_ENTRY = "Compare with the pinned review and restore the entry."
POSITIONS = frozenset(
    (276, 403, 427, 431, 787, 809, 828, 830, 1413, 1487, 1570, 1614, 1704, 2152, 2155, 2289)
)
KIND = "mim-projected-sssom-withdrawals/v1"
ENTRY_FIELDS = {
    "source_position",
    "owner_record",
    "owner_record_sha256",
    "row_sha256",
    "from",
    "to",
    "reason",
    "evidence",
}


def require(value: bool, message: str) -> None:
    if not value:
        raise ValueError("SSSOM withdrawal: " + message)


def apply_withdrawals(root: Path, loaded: dict, *, policy_root: Path | None = None) -> dict:
    """Apply the committed negative list to an already verified frozen projection."""
    from mediaingredientmech.export.reviewed_sssom import _check_snapshot, row_sha256

    if "identity_projection" not in loaded["review"]:
        return loaded
    root = root.resolve()
    policy_root = (policy_root or root).resolve()
    require(
        loaded["review_path"].resolve() == safe_path(root, MAPPING_REVIEW),
        "unexpected projected review",
    )
    snapshots = dict(loaded["input_snapshot"])

    def read(name: str, expected: str | None = None) -> tuple[dict, str]:
        path = safe_path(policy_root, name)
        require(path.is_file(), "missing regular input: " + name)
        raw = path.read_bytes()
        digest = sha(raw)
        require(expected is None or digest == expected, "stale evidence: " + name)
        require(path not in snapshots or snapshots[path] == digest, "conflicting input: " + name)
        snapshots[path] = digest
        return document(raw), digest

    manifest, manifest_sha = read(MANIFEST)
    require(
        set(manifest) == {"kind", "review", "review_sha256", "source_sha256", "entries"},
        "unexpected manifest fields",
    )
    require(manifest["kind"] == KIND, "unexpected contract")
    require(
        manifest["review"] == MAPPING_REVIEW
        and manifest["review_sha256"] == loaded["review_sha256"]
        and manifest["source_sha256"] == loaded["review"]["source_sha256"],
        "stale review or source",
    )
    entries = manifest["entries"]
    require(isinstance(entries, list), "entries must be a list")
    decisions = deepcopy(loaded["decisions"])
    seen: set[int] = set()
    evidence_hashes = {}
    for entry in entries:
        require(isinstance(entry, dict) and set(entry) == ENTRY_FIELDS, "unexpected entry fields")
        position = entry["source_position"]
        require(type(position) is int and position in POSITIONS, "unlisted position")
        require(position not in seen, "duplicate position")
        seen.add(position)
        require(
            entry["from"] == "SUPPORTED" and entry["to"] == "WITHHOLD",
            "only SUPPORTED to WITHHOLD is allowed",
        )
        require(isinstance(entry["reason"], str) and bool(entry["reason"].strip()), "blank reason")
        decision, row = decisions[position - 1], loaded["rows"][position - 1]
        owner = decision["owner_record"]
        require(
            decision["source_position"] == position and decision["disposition"] == "SUPPORTED",
            "stale prior decision",
        )
        location = f"{MANIFEST}, source position {position}."
        require(
            entry["owner_record"] == owner,
            f"{location} The owner file path no longer matches. {RESTORE_ENTRY}",
        )
        require(
            entry["row_sha256"] == decision["row_sha256"] == row_sha256(row),
            f"{location} The mapping row no longer matches. {RESTORE_ENTRY}",
        )
        require(
            entry["owner_record_sha256"]
            == loaded["review"]["record_inputs"][owner]
            == sha(safe_path(root, owner).read_bytes()),
            f"{location} The owner file checksum no longer matches. {RESTORE_ENTRY}",
        )
        evidence = entry["evidence"]
        require(
            isinstance(evidence, dict) and set(evidence) == {"path", "sha256", "key"},
            "invalid evidence pointer",
        )
        require(
            isinstance(evidence["key"], str) and evidence["key"] == str(position),
            "invalid evidence key",
        )
        proof, digest = read(evidence["path"], evidence["sha256"])
        evidence_hashes[evidence["path"]] = digest
        expected = {
            k: entry[k]
            for k in (
                "source_position",
                "owner_record",
                "owner_record_sha256",
                "row_sha256",
                "reason",
            )
        }
        expected["disposition"] = "WITHHOLD"
        actual = proof.get("entries", {}).get(evidence["key"])
        require(
            isinstance(actual, dict) and all(actual.get(k) == v for k, v in expected.items()),
            "evidence disagrees with withdrawal",
        )
        decision.update(
            disposition="WITHHOLD",
            review_reason=entry["reason"],
            review_evidence=evidence["path"],
            evidence_key=evidence["key"],
        )
    missing = sorted(POSITIONS - seen)
    positions = ", ".join(map(str, missing))
    require(
        seen == POSITIONS,
        (
            f"{MANIFEST}. Missing entry at source position {positions}. {RESTORE_ENTRY}"
            if len(missing) == 1
            else f"{MANIFEST}. Missing entries at source positions {positions}. "
            "Compare with the pinned review and restore each entry."
        ),
    )
    result = dict(loaded, decisions=decisions, input_snapshot=snapshots)
    result["withdrawals"] = {
        "kind": KIND,
        "manifest": MANIFEST,
        "manifest_sha256": manifest_sha,
        "evidence": evidence_hashes,
        "positions": sorted(seen),
        "scope": "Standalone SSSOM only; frozen proof and graph/companion dispositions unchanged",
        "scientific_approval_added": False,
    }
    _check_snapshot(result)
    return result
