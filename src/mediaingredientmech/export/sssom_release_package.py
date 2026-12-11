"""Build a deterministic local SSSOM candidate; never publish or install it."""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from collections import Counter
from pathlib import Path
from string import Template

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.curie import mim_curie_for_stem
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export.release_directory import staged_release
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.identity_projection import MAPPING_REVIEW
from mediaingredientmech.stable_ids import LIFECYCLE_PATH, REGISTRY_PATH
from mediaingredientmech.validation.frozen_release_proof import frozen_root

NOTES = "docs/sssom-release-20261203-notes.md"
ARCHIVE = "mim-reviewed-sssom.tar.gz"
PREVIOUS_REVISION = "484082707b2a175cffebad3cbf46f3b39f66ca3d"
PREVIOUS_SOURCE_SHA = "761b7dee1e7eef7ecd999a848f6188fe1a0d394c79a8b53b957c2e477cec9f3f"
PREVIOUS_REVIEW_SHA = "2e621761622ca6573366958288024f9c71d74cf161858015f7e968d22b87e2c5"


def clean_head(root: Path) -> str:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=root, timeout=30).decode().strip()

    require(
        not git("status", "--porcelain", "--untracked-files=normal"),
        "package requires a clean checkout",
    )
    return git("rev-parse", "HEAD")


def archive(files: dict[str, bytes]) -> bytes:
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", filename="", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name, raw in sorted(files.items()):
                item = tarfile.TarInfo(name)
                item.size, item.mtime, item.mode = len(raw), 0, 0o644
                item.uid = item.gid = 0
                item.uname = item.gname = ""
                tar.addfile(item, io.BytesIO(raw))
    return output.getvalue()


def package_products(
    files: dict[str, bytes],
    manifest: dict,
    head: str,
    notes: bytes,
    subject_ids: bytes,
    license_data: bytes,
    comparison: dict | None = None,
) -> dict[str, bytes]:
    counts = manifest["counts"]
    require(
        counts["supported"] > 0, "package refuses zero supported rows; inspect selection failures"
    )
    values = {
        **counts,
        "withdrawal_count": len(manifest["withdrawals"].get("positions", [])),
        **(comparison or {}),
    }
    rendered_notes = Template(notes.decode()).substitute(values).encode()
    readme = f"""# MediaIngredientMech reviewed SSSOM

Producer commit: `{head}`.
Source SSSOM SHA256: `{manifest["source_sha256"]}`.
Frozen review SHA256: `{manifest["review_sha256"]}`.
Withdrawal manifest SHA256: `{manifest["withdrawals"]["manifest_sha256"]}`.

Source rows: {counts["source"]}; supported: {counts["supported"]}; withheld: {counts["withhold"]}.
The complete original row payloads occur exactly once across the two tables.
Use only `ingredient_mappings.sssom.tsv` as supported mappings.
`withheld_mappings.sssom.tsv` is an unapproved review backlog.
`mapping-dispositions.tsv` preserves every position, owner, row hash, reason and evidence reference.
`manifest.json` binds the native selection, withdrawal inputs and table hashes.

The exact producer and disposition evidence determine this package's contents.
Publication authorization is separate from integrity validation.
No imported positive scientific decisions, KGX installation or production update are implied.
The supported graph is a separate, unchanged product and is not certified by this package.

`subject-id-migration.tsv` maps legacy filename subject IDs to permanent MIM IDs
using the proved identity-only migration, including mapped and unmapped owners.
The table does not approve external ontology mappings or merge concepts.
Project-authored data are CC BY 4.0 (CC-BY-4.0); see `LICENSE-DATA`. Attribute MediaIngredientMech
and contributors, retain source attributions and indicate changes. Third-party
material retains its own terms; earlier releases retain their offered licences.

`SHA256SUMS` covers the seven payload files and is included inside the archive.
The archive contains payloads plus `SHA256SUMS`, in sorted order, with fixed metadata.
`{ARCHIVE}.sha256` separately checks the archive, avoiding a checksum cycle.
Check with `shasum -a 256 -c SHA256SUMS`.
Reproduce from this clean producer commit using:
`just package-reviewed-sssom <new-output-directory>`.

""".encode() + rendered_notes
    if "successor_selection" in manifest:
        successor = manifest["successor_selection"]
        source_url = f"https://raw.githubusercontent.com/CultureBotAI/MediaIngredientMech/{head}"
        readme = f"""# MediaIngredientMech reviewed SSSOM

Producer commit: `{head}`.
Current mapping review: `{successor["mapping_review"]}` at SHA-256 `{manifest["review_sha256"]}`.
Canonical SSSOM SHA-256: `{manifest["source_sha256"]}`.

The supported table has {counts["supported"]} of {counts["source"]} rows. The other
{counts["withhold"]} rows are available for curation in `withheld_mappings.sssom.tsv`.
`mapping-dispositions.tsv` gives each original position, owner, evidence and decision.
Compared with the December release, {successor["kept"]} supported mapping keys
remain supported, {successor["new"]} are newly supported and {successor["withdrawn_from_supported"]}
are no longer supported. This comparison uses subject, predicate and object.

`manifest.json` binds the policy assessment, current companion review and December
withdrawals. `subject-id-migration.tsv` translates legacy ingredient IDs.

The complete mint registry includes ingredients with no SSSOM row. Read it with
the lifecycle ledger to identify retirements and replacements. Verify both files
against their SHA-256 entries under `inputs` in this producer's mapping review.
[Mint registry]({source_url}/{REGISTRY_PATH.as_posix()}) · [Lifecycle ledger]({source_url}/{LIFECYCLE_PATH.as_posix()}) · [Mapping review]({source_url}/{successor["mapping_review"]})

A permanent ID can persist on a rejected ingredient record. Before using it as a
KG-Microbe endpoint, check the current record and its reviewed source-to-material binding.

See `LICENSE-DATA` for the CC BY 4.0 terms on project-authored data.
Verify all payloads with `shasum -a 256 -c SHA256SUMS`. Reproduce in a clean
checkout with `just package-reviewed-sssom <new-output-directory> {successor["mapping_review"]}`.
""".encode()
    result = {
        **files,
        "README.md": readme,
        "subject-id-migration.tsv": subject_ids,
        "LICENSE-DATA": license_data,
    }
    result["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(raw).hexdigest()}  {name}\n" for name, raw in sorted(result.items())
    ).encode()
    result[ARCHIVE] = archive(result)
    result[ARCHIVE + ".sha256"] = (
        hashlib.sha256(result[ARCHIVE]).hexdigest() + "  " + ARCHIVE + "\n"
    ).encode()
    return result


def subject_migration(root: Path) -> bytes:
    frozen = frozen_root(root)
    entries = ip.document((frozen / ip.MANIFEST).read_bytes())["records"]
    rows = [
        {
            "old_subject_id": mim_curie_for_stem(Path(r["path"]).stem),
            "new_subject_id": r["mim_id"],
            "owner_record": r["path"],
        }
        for r in entries
    ]
    require(len({r["old_subject_id"] for r in rows}) == len(rows), "ambiguous historical subject")
    return native._tsv(["old_subject_id", "new_subject_id", "owner_record"], rows)


def previous_release_comparison(root: Path, files: dict[str, bytes], subject_ids: bytes) -> dict:
    """Count exact mapping keys after ID migration, using the pinned prior release.

    Payload equality is not asserted: annotations and evidence have changed.
    The previous commit is an ancestor of the retained f104 archival dependency.
    No network acquisition or historical source modification occurs here.
    """
    review_name = "reports/sssom_completion_20260921/review.json"
    prior = ip.revision_files(root, PREVIOUS_REVISION, [ip.SOURCE, review_name])
    require(
        ip.sha(prior[ip.SOURCE]) == PREVIOUS_SOURCE_SHA
        and ip.sha(prior[review_name]) == PREVIOUS_REVIEW_SHA,
        "previous release source/review differs",
    )
    review = ip.document(prior[review_name])
    old_metadata, _, old_rows = native.read_sssom(root / ip.SOURCE, content=prior[ip.SOURCE])
    _, _, current_rows = native.read_sssom(
        root / ip.SOURCE, content=files["ingredient_mappings.sssom.tsv"]
    )
    aliases = {
        r["old_subject_id"]: r["new_subject_id"]
        for r in csv.DictReader(io.StringIO(subject_ids.decode()), delimiter="\t")
    }
    require(len(review["decisions"]) == len(old_rows), "incomplete previous release decisions")
    old_keys = set()
    dispositions: Counter[str] = Counter()
    for position, (row, decision) in enumerate(zip(old_rows, review["decisions"], strict=True), 1):
        require(
            decision["source_position"] == position
            and decision["row_sha256"] == native.row_sha256(row),
            "previous release decision differs",
        )
        dispositions[decision["disposition"]] += 1
        if decision["disposition"] == "SUPPORTED":
            old_keys.add((aliases[row["subject_id"]], row["predicate_id"], row["object_id"]))
    current_keys = {(r["subject_id"], r["predicate_id"], r["object_id"]) for r in current_rows}
    require(
        len(old_keys) == dispositions["SUPPORTED"] and len(current_keys) == len(current_rows),
        "ambiguous release mapping keys",
    )
    asymmetric = [
        r for r in current_rows if r["predicate_id"] in {"skos:narrowMatch", "skos:broadMatch"}
    ]
    asymmetric_table = (
        "\n".join(
            f"- `{r['subject_id']}` ({r['subject_label']}) `{r['predicate_id']}` `{r['object_id']}`."
            for r in asymmetric
        )
        or "No asymmetric mappings are supported in this selection."
    )
    require(
        old_metadata["license"] == "https://creativecommons.org/publicdomain/zero/1.0/",
        "previous release licence differs",
    )
    return {
        "prior_source": len(old_rows),
        "prior_supported": dispositions["SUPPORTED"],
        "prior_withhold": dispositions["WITHHOLD"],
        "kept": len(old_keys & current_keys),
        "gone": len(old_keys - current_keys),
        "new": len(current_keys - old_keys),
        "asymmetric_count": len(asymmetric),
        "asymmetric_table": asymmetric_table,
        "prior_source_sha256": PREVIOUS_SOURCE_SHA,
        "prior_review_sha256": PREVIOUS_REVIEW_SHA,
    }


def expected(
    root: Path, review: Path = Path(MAPPING_REVIEW)
) -> tuple[dict[str, bytes], dict, dict]:
    root = root.resolve()
    head = clean_head(root)
    loaded = release.load_release_review(root, review)
    files, manifest = release.products(loaded)
    notes = b""
    if "successor_selection" not in manifest:
        notes = (root / NOTES).read_bytes()
        loaded["input_snapshot"][root / NOTES] = hashlib.sha256(notes).hexdigest()
    license_data = (root / "LICENSE-DATA").read_bytes()
    loaded["input_snapshot"][root / "LICENSE-DATA"] = hashlib.sha256(license_data).hexdigest()
    subject_ids = subject_migration(root)
    comparison = (
        None
        if "successor_selection" in manifest
        else previous_release_comparison(root, files, subject_ids)
    )
    result = package_products(files, manifest, head, notes, subject_ids, license_data, comparison)
    native._check_snapshot(loaded)
    require(clean_head(root) == head, "producer changed during packaging")
    return result, manifest, loaded


def validate(root: Path, output: Path, *, review: Path = Path(MAPPING_REVIEW)) -> dict:
    files, manifest, loaded = expected(root, review)
    require(not output.is_symlink() and output.is_dir(), "package must be a regular directory")
    require(
        {p.name for p in output.iterdir()} == set(files), "unexpected or missing package member"
    )
    for name, raw in files.items():
        path = output / name
        require(
            not path.is_symlink() and path.is_file() and path.read_bytes() == raw,
            "package differs: " + name,
        )
    native._check_snapshot(loaded)
    return {
        "integrity": "PASS",
        "producer_commit": clean_head(root),
        "counts": manifest["counts"],
        "artifacts": {
            name: {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
            for name, raw in sorted(files.items())
        },
    }


def build(root: Path, output: Path, *, review: Path = Path(MAPPING_REVIEW)) -> dict:
    files, _, loaded = expected(root, review)
    native._check_snapshot(loaded)
    with staged_release(output, files) as stage:
        receipt = validate(root, stage, review=review)
        native._check_snapshot(loaded)
    return receipt


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--review", type=Path, default=Path(MAPPING_REVIEW))
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    result = (validate if args.validate_only else build)(args.root, args.output, review=args.review)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
