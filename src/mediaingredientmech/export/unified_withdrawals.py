"""Withhold withdrawn record/target pairs from the unified ingredient lookup."""

import csv
import io
from pathlib import Path

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from mediaingredientmech.export.sssom_withdrawals import KIND, MANIFEST, require
from mediaingredientmech.identity_projection import SOURCE, document, sha

IDENTITY_COLUMNS = ("chebi_id", "culturemech_term_id", "mim_id", "kg_microbe_node_id", "cas_rn")


def withdrawn_pairs(root: Path) -> set[tuple[str, str]]:
    """Resolve the release ledger by verified SSSOM row, never by ingredient name."""
    manifest = document((root / MANIFEST).read_bytes())
    source = (root / SOURCE).read_bytes()
    require(manifest["kind"] == KIND, "unexpected contract")
    require(sha(source) == manifest["source_sha256"], "stale source SSSOM")
    _, _, rows = read_sssom(root / SOURCE, content=source)
    pairs = set()
    for entry in manifest["entries"]:
        position = entry["source_position"]
        require(type(position) is int and 1 <= position <= len(rows), "invalid source position")
        row = rows[position - 1]
        require(entry["from"] == "SUPPORTED" and entry["to"] == "WITHHOLD", "invalid withdrawal")
        require(row_sha256(row) == entry["row_sha256"], f"source row {position} differs")
        pairs.add((row["subject_id"], row["object_id"]))
    return pairs


def legacy_owners(root: Path) -> dict[str, str]:
    """Only the old ten-column snapshot needs the unique legacy ID to owner join."""
    owners: dict[str, set[str]] = {}
    with (root / "docs/data/label_index.csv").open(encoding="utf-8", newline="") as stream:
        for entry in csv.DictReader(stream):
            if entry["identifier"]:
                owners.setdefault(entry["identifier"], set()).add(entry["mim_id"])
    return {key: next(iter(ids)) for key, ids in owners.items() if len(ids) == 1}


def filter_table(
    raw: bytes, pairs: set[tuple[str, str]], *, legacy: dict[str, str] | None = None
) -> bytes:
    """Keep the owner and source context. Copy unaffected TSV records verbatim."""
    lines = io.StringIO(raw.decode("utf-8"), newline="").readlines()
    reader = csv.reader(lines, delimiter="\t", strict=True)
    fields = next(reader, [])
    required = {"ingredient_name", "mapping_status", *IDENTITY_COLUMNS}
    if legacy is None:
        required.add("mim_record_id")
    if len(set(fields)) != len(fields) or not required.issubset(fields):
        raise ValueError("Expected unique unified columns including mim_record_id")
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    start = reader.line_num
    output.writelines(lines[:start])
    for cells in reader:
        if len(cells) != len(fields):
            raise ValueError(f"Malformed unified row {start + 1}")
        row = dict(zip(fields, cells, strict=True))
        owner = row.get("mim_record_id", "") if legacy is None else legacy.get(row["mim_id"], "")
        if legacy is None and row["mim_id"] and not owner:
            raise ValueError(f"Missing mim_record_id at row {start + 1}")
        matched = False
        for column in IDENTITY_COLUMNS:
            target = row[column]
            if column == "cas_rn" and target:
                target = "cas:" + target
            if (owner, target) in pairs:
                # mim_id is the record lookup key required by the rejection ledger.
                # A withdrawal changes support, not the identity of that record.
                if column != "mim_id":
                    row[column] = ""
                matched = True
        if matched:
            row["mapping_status"] = "WITHDRAWN"
            writer.writerow(row.values())
        else:
            output.writelines(lines[start : reader.line_num])
        start = reader.line_num
    return output.getvalue().encode("utf-8")
