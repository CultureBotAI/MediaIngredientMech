#!/usr/bin/env python3
"""
Generate index files for all MediaIngredientMech records.

Creates JSON, CSV, and Markdown exports for easy reference.
"""

import argparse
import csv
import json
import sys
import tempfile
from collections.abc import Mapping
from pathlib import Path

import yaml

_project_root = Path(__file__).resolve().parents[1]
_src = _project_root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

from mediaingredientmech.utils.culturemech_occurrences import (  # noqa: E402
    effective_occurrence_statistics,
    membership_counts,
)


def load_records(path: Path) -> list[dict]:
    """Load the aggregate collection that drives one curated index."""
    doc = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
    records = doc.get('ingredients')
    if not isinstance(records, list):
        raise ValueError(f"{path} does not contain an ingredients list")
    return records


def _total_occurrences(
    record: dict,
    counts_by_id: Mapping[str, tuple[int, int]] | None = None,
) -> int:
    return effective_occurrence_statistics(record, counts_by_id)[1]


def generate_json_index(
    records: list[dict],
    output_path: Path,
    counts_by_id: Mapping[str, tuple[int, int]] | None = None,
) -> None:
    """Generate JSON index with key fields."""
    index = []

    for record in records:
        entry = {
            'identifier': record.get('identifier'),
            'mim_id': record.get('mim_id'),
            'preferred_term': record.get('preferred_term'),
            'mapping_status': record.get('mapping_status'),
            'occurrences': _total_occurrences(record, counts_by_id),
        }

        # Add ontology mapping if exists
        om = record.get('ontology_mapping')
        if isinstance(om, dict):
            entry['ontology_id'] = om.get('ontology_id')
            entry['ontology_source'] = om.get('ontology_source')
            entry['mapping_quality'] = om.get('mapping_quality')

        index.append(entry)

    with open(output_path, 'w') as f:
        json.dump(index, f, indent=2)

    print(f"✓ Created {output_path} ({len(index)} records)")


def generate_csv_index(
    records: list[dict],
    output_path: Path,
    counts_by_id: Mapping[str, tuple[int, int]] | None = None,
) -> None:
    """Generate CSV index with key fields."""
    with open(output_path, 'w', newline='') as f:
        # Use repository-stable LF endings so changed rows pass `git diff --check`
        # on every platform.
        writer = csv.writer(f, lineterminator='\n')

        # Header
        writer.writerow([
            'identifier',
            'preferred_term',
            'mapping_status',
            'ontology_id',
            'ontology_source',
            'mapping_quality',
            'occurrences',
            'mim_id',
        ])

        # Rows
        for record in records:
            om = record.get('ontology_mapping') or {}
            writer.writerow([
                record.get('identifier', ''),
                record.get('preferred_term', ''),
                record.get('mapping_status', ''),
                om.get('ontology_id', ''),
                om.get('ontology_source', ''),
                om.get('mapping_quality', ''),
                _total_occurrences(record, counts_by_id),
                record.get('mim_id', ''),
            ])

    print(f"✓ Created {output_path} ({len(records)} records)")


def generate_markdown_index(
    records: list[dict],
    output_path: Path,
    title: str,
    counts_by_id: Mapping[str, tuple[int, int]] | None = None,
) -> None:
    """Generate Markdown index with formatted tables."""
    lines = [f"# {title}\n"]

    # Summary stats
    total = len(records)
    mapped = sum(1 for r in records if r.get('mapping_status') == 'MAPPED')
    unmapped = sum(1 for r in records if r.get('mapping_status') == 'UNMAPPED')
    other = total - mapped - unmapped
    total_occurrences = sum(_total_occurrences(r, counts_by_id) for r in records)

    lines.append(f"**Total Records**: {total}\n")
    lines.append(f"**Mapped**: {mapped} ({mapped/total*100:.1f}%)\n")
    lines.append(f"**Unmapped**: {unmapped} ({unmapped/total*100:.1f}%)\n")
    if other:
        lines.append(f"**Other statuses**: {other} ({other/total*100:.1f}%) — REJECTED, NEEDS_EXPERT, PENDING_REVIEW, IN_PROGRESS, AMBIGUOUS\n")
    lines.append(f"**Total Occurrences**: {total_occurrences:,}\n")
    lines.append("\n---\n\n")

    # Mapped ingredients table
    if mapped > 0:
        lines.append("## Mapped Ingredients\n\n")
        lines.append("| Identifier | Preferred Term | Ontology ID | Source | Quality | Occurrences |\n")
        lines.append("|---|---|---|---|---|---|\n")

        for record in records:
            if record.get('mapping_status') != 'MAPPED':
                continue

            om = record.get('ontology_mapping') or {}
            lines.append(
                f"| {record.get('identifier', '')} "
                f"| {record.get('preferred_term', '')} "
                f"| {om.get('ontology_id', '')} "
                f"| {om.get('ontology_source', '')} "
                f"| {om.get('mapping_quality', '')} "
                f"| {_total_occurrences(record, counts_by_id)} |\n"
            )

        lines.append("\n")

    # Unmapped ingredients table
    if unmapped > 0:
        lines.append("## Unmapped Ingredients\n\n")
        lines.append("| Identifier | Preferred Term | Status | Occurrences |\n")
        lines.append("|---|---|---|---|\n")

        for record in records:
            if record.get('mapping_status') != 'UNMAPPED':
                continue

            lines.append(
                f"| {record.get('identifier', '')} "
                f"| {record.get('preferred_term', '')} "
                f"| {record.get('mapping_status', '')} "
                f"| {_total_occurrences(record, counts_by_id)} |\n"
            )

        lines.append("\n")

    # Other-status ingredients table (REJECTED, NEEDS_EXPERT, PENDING_REVIEW,
    # IN_PROGRESS, AMBIGUOUS — anything that isn't MAPPED or UNMAPPED).
    # Keeps the digest self-consistent: every record in `records` appears in
    # exactly one of the three sections so the summary counts add up.
    if other > 0:
        lines.append("## Other Statuses\n\n")
        lines.append("| Identifier | Preferred Term | Status | Ontology ID | Representative | Occurrences |\n")
        lines.append("|---|---|---|---|---|---|\n")

        for record in records:
            status = record.get('mapping_status')
            if status in ('MAPPED', 'UNMAPPED'):
                continue
            om = record.get('ontology_mapping') or {}
            lines.append(
                f"| {record.get('identifier', '')} "
                f"| {record.get('preferred_term', '')} "
                f"| {status or ''} "
                f"| {om.get('ontology_id', '')} "
                f"| {record.get('representative', '')} "
                f"| {_total_occurrences(record, counts_by_id)} |\n"
            )

        lines.append("\n")

    with open(output_path, 'w') as f:
        f.writelines(lines)

    print(f"✓ Created {output_path}")


def generate_indexes(output_dir: Path) -> None:
    """Generate all index files from the two curated collections."""
    print("=" * 80)
    print("GENERATING INDEX FILES")
    print("=" * 80)
    print()

    mapped_records = load_records(Path('data/curated/mapped_ingredients.yaml'))
    print(f"Loaded {len(mapped_records)} mapped ingredients")

    unmapped_records = load_records(Path('data/curated/unmapped_ingredients.yaml'))
    print(f"Loaded {len(unmapped_records)} unmapped ingredients")
    print()

    all_records = mapped_records + unmapped_records
    print(f"Total: {len(all_records)} ingredients")
    print()

    counts_by_id = membership_counts(Path("mappings/culturemech_recipe_membership.tsv"))

    output_dir.mkdir(parents=True, exist_ok=True)

    # Generate JSON
    print("Generating JSON indexes...")
    generate_json_index(mapped_records, output_dir / 'mapped_ingredients_index.json', counts_by_id)
    generate_json_index(unmapped_records, output_dir / 'unmapped_ingredients_index.json', counts_by_id)
    generate_json_index(all_records, output_dir / 'all_ingredients_index.json', counts_by_id)
    print()

    # Generate CSV
    print("Generating CSV indexes...")
    generate_csv_index(mapped_records, output_dir / 'mapped_ingredients_index.csv', counts_by_id)
    generate_csv_index(unmapped_records, output_dir / 'unmapped_ingredients_index.csv', counts_by_id)
    generate_csv_index(all_records, output_dir / 'all_ingredients_index.csv', counts_by_id)
    print()

    # Generate Markdown
    print("Generating Markdown indexes...")
    generate_markdown_index(mapped_records, output_dir / 'MAPPED_INGREDIENTS.md', 'Mapped Ingredients Index', counts_by_id)
    generate_markdown_index(unmapped_records, output_dir / 'UNMAPPED_INGREDIENTS.md', 'Unmapped Ingredients Index', counts_by_id)
    generate_markdown_index(all_records, output_dir / 'ALL_INGREDIENTS.md', 'Complete Ingredients Index', counts_by_id)
    print()

    print("=" * 80)
    print("✓ ALL INDEX FILES GENERATED")
    print("=" * 80)
    print()
    print(f"Files created in {output_dir}/:")
    print("  JSON: *_index.json (machine-readable)")
    print("  CSV:  *_index.csv (spreadsheet-compatible)")
    print("  MD:   *.md (human-readable)")


def check_indexes(output_dir: Path) -> int:
    """Compare only the index families, leaving collections and reports alone."""
    with tempfile.TemporaryDirectory() as tmp:
        scratch = Path(tmp)
        generate_indexes(scratch)
        expected = {path.name for path in scratch.iterdir()}
        present = {
            path.name
            for pattern in ("*_index.csv", "*_index.json", "*_INGREDIENTS.md")
            for path in output_dir.glob(pattern)
            if path.is_file()
        }
        failed = False
        for name in sorted(expected | present):
            path = output_dir / name
            if name not in present:
                reason = "missing"
            elif name not in expected:
                reason = "extra"
            elif path.read_bytes() != (scratch / name).read_bytes():
                reason = "stale"
            else:
                continue
            print(f"{reason}: {path}", file=sys.stderr)
            failed = True
    if failed:
        print("Check extra indexes and run 'just export-indexes' to refresh the indexes.", file=sys.stderr)
    return int(failed)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the data/curated index files.")
    parser.add_argument("--output-dir", type=Path, default=Path("data/curated"))
    parser.add_argument("--check", action="store_true", help="Compare indexes without rewriting them")
    args = parser.parse_args(argv)
    if args.check:
        return check_indexes(args.output_dir)
    generate_indexes(args.output_dir)
    return 0


if __name__ == '__main__':
    sys.exit(main())
