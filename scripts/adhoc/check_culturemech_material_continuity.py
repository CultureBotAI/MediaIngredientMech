"""Reconcile historical CultureMech material identities with native MIM owners for #1646, 2026-12-07.

Inputs are the M5 historical review and original owner directory, complete source reference crosswalk,
frozen source vocabulary, December external dispositions and a native Git revision. Outputs are private
material-only continuity decisions. A positive row is an existing-owner lead for the new source review.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rows(path, pin=None):
    raw = path.read_bytes()
    if pin and digest(raw) != pin:
        raise ValueError(f"Input differs from its retained provenance: {path.name}")
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"))


def run(args):
    review = rows(args.bindings, "563babf77d2db5f0739b642ecca8d46344f0eb43539a0945a7b7ea82769da551")
    history = rows(args.history, "d13433daddd156a34f55bcd2f12dd66f1de4cdb53c63159b92638e1a0c9773ce")
    release = rows(
        args.dispositions, "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c"
    )
    cases = {r["case_id"]: r for r in history if r["old_disposition"] == "SUPPORTED"}
    refs = {r["combined_source_id"] for r in history}
    frozen = {r["source_id"] for r in rows(args.vocabulary) if r["producer"] == "CultureMech"}
    if (
        refs != frozen
        or len(refs) != 5007
        or len(cases) != 623
        or set(cases) != {r["case_id"] for r in review}
    ):
        raise ValueError("Historical cases differ from the frozen CultureMech source universe")
    targets = defaultdict(list)
    for row in release:
        if row["predicate_id"] == "skos:exactMatch":
            targets[(row["owner_record"], row["object_id"])].append(row)
    if not re.fullmatch("[0-9a-f]{40}", args.revision):
        raise ValueError("An immutable native revision is required")
    migration_path = "reports/stable_ids_1265_20261108/migration.json"
    command = [
        "git",
        "-C",
        str(args.repo),
        "archive",
        args.revision,
        "--",
        "data/ingredients",
        migration_path,
    ]
    native = {}
    migration = {}
    with tarfile.open(fileobj=io.BytesIO(subprocess.check_output(command))) as archive:
        needed = {r["owner_record"] for r in review}
        for member in archive:
            if member.name in needed and member.isfile():
                native[member.name] = archive.extractfile(member).read()
            elif member.name == migration_path and member.isfile():
                raw = archive.extractfile(member).read()
                if (
                    digest(raw)
                    != "0c51b35d1f9e9784854627f8c05fd634d6af50530c98f1779e2b5bb8fb746121"
                ):
                    raise ValueError("Native permanent-ID migration receipt changed")
                migration = {r["path"]: r for r in json.loads(raw)["records"]}
    if not migration:
        raise ValueError("Missing native permanent-ID migration")
    results = []
    changed_fields = Counter()
    for row in review:
        cid = row["case_id"]
        old = cases[cid]
        source_id, path = old["combined_source_id"], row["owner_record"]
        if args.case and cid != args.case:
            continue
        if (path, row["owner_record_sha256"]) != (old["historical_owner"], old["old_owner_sha256"]):
            raise ValueError(f"Historical reviewers identify different material records for {cid}")
        if not re.fullmatch(r"data/ingredients/(mapped|unmapped)/[^/]+\.yaml", path):
            raise ValueError("Unexpected native owner path")
        original = (args.original / path).read_bytes()
        if digest(original) != old["old_owner_sha256"]:
            raise ValueError(f"Original material record does not reproduce at {cid}")
        before = yaml.safe_load(original)
        if before["identifier"] != row["mim_identifier"]:
            raise ValueError(f"Changed original native identifier at {cid}")
        target = row["mim_identifier"]
        owner, sha, changes = "", "", []
        status = "no_current_owner_at_historical_path"
        if path in native:
            current = yaml.safe_load(native[path])
            sha = digest(native[path])
            accession = current.pop("mim_id")
            matching = targets[path, target]
            changes = sorted(
                k
                for k in current.keys() | before.keys()
                if k not in current or k not in before or current[k] != before[k]
            )
            changed_fields.update(changes)
            migrated = migration.get(path, {})
            exact_migration = (
                migrated.get("before_sha256") == digest(original)
                and migrated.get("after_sha256") == sha
                and migrated.get("mim_id") == accession
            )
            if not exact_migration:
                status = "material_document_changed_beyond_permanent_id"
            elif len(matching) != 1 or matching[0]["disposition"] != "SUPPORTED":
                status = "exact_target_requires_current_review"
            elif (matching[0]["subject_id"], matching[0]["owner_record_sha256"]) != (
                accession,
                sha,
            ):
                status = "current_owner_differs_from_released_target"
            elif not re.fullmatch(r"MIM:[0-9]{7}", accession):
                raise ValueError("Invalid permanent MIM accession")
            else:
                owner, status = accession, "historical_material_and_current_exact_mapping_agree"
        results.append(
            dict(
                source_id=source_id,
                case_id=cid,
                mim_id=owner,
                source_target=target,
                historical_owner_sha256=digest(original),
                native_owner_sha256=sha,
                changed_native_fields="|".join(changes),
                status=status,
            )
        )
    if len(results) != (1 if args.case else 623):
        raise ValueError("Incomplete historical review selection")
    args.out.mkdir(parents=True, exist_ok=False)
    with (args.out / "material-continuity.tsv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, results[0].keys(), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    summary = {
        "scope": "Historical source review and current physical material continuity. Current source-link admission is separate.",
        "historically_withheld": 4384,
        "historically_supported": 623,
        "current_native_revision": args.revision,
        "checked": len(results),
        "changed_native_fields": dict(changed_fields),
        "actions": dict(Counter(r["status"] for r in results)),
        "distinct_continuous_owners": len({r["mim_id"] for r in results if r["mim_id"]}),
        "material_continuity_sha256": digest((args.out / "material-continuity.tsv").read_bytes()),
    }
    (args.out / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("bindings", "history", "dispositions", "vocabulary", "original", "repo", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--revision", required=True)
    ap.add_argument("--case")
    run(ap.parse_args())
