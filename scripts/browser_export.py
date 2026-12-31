#!/usr/bin/env python3
"""Browser data exporter for MediaIngredientMech.

Transforms ingredient YAML files into JSON for web browser interface.
Generates searchable, filterable ingredient catalog with statistics. Set
SOURCE_DATE_EPOCH (Unix seconds) to reproduce the UTC generation timestamp.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from pathlib import Path

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# Ensure the src package is importable when running the script directly
_project_root = Path(__file__).resolve().parents[1]
_src = _project_root / "src"
if str(_src) not in sys.path:
    sys.path.insert(0, str(_src))

from mediaingredientmech.occurrence_coverage import (  # noqa: E402
    Coverage,
    default_coverage,
    occurrence_view,
)
from mediaingredientmech.render_ingredient_pages import slug_for  # noqa: E402
from mediaingredientmech.stable_ids import resolver_url  # noqa: E402
from mediaingredientmech.content_profile import PROFILE, content_vector, labeled_synonyms  # noqa: E402
from mediaingredientmech.synonym_policy import is_resolving_synonym  # noqa: E402
from mediaingredientmech.utils.culturemech_occurrences import (  # noqa: E402
    membership_counts,
)
from mediaingredientmech.utils.export_time import export_time  # noqa: E402
from mediaingredientmech.utils.yaml_handler import load_yaml  # noqa: E402

console = Console()


def extract_ingredient_for_browser(
    ingredient: dict,
    source_file: str,
    counts_by_id: Mapping[str, tuple[int, int]] | None = None,
    coverage: Coverage | None = None,
) -> dict:
    """Extract ingredient data into browser-friendly format.

    Args:
        ingredient: IngredientRecord data.
        source_file: Source filename.
        counts_by_id: Optional (media_count, total_occurrences) map from membership edges.

    Returns:
        Browser-friendly ingredient record.
    """
    # Core fields
    identifier = ingredient.get('identifier', 'UNKNOWN')
    mim_id = ingredient.get('mim_id')
    stable_url = resolver_url(mim_id)
    preferred_term = ingredient.get('preferred_term', 'Unknown')
    mapping_status = ingredient.get('mapping_status', 'UNKNOWN')

    # Ontology mapping
    ontology_mapping = ingredient.get('ontology_mapping') or {}
    ontology_id = ontology_mapping.get('ontology_id', '')
    ontology_label = ontology_mapping.get('ontology_label', '')
    ontology_source = ontology_mapping.get('ontology_source', '')
    mapping_quality = ontology_mapping.get('mapping_quality', '')

    # Synonyms
    synonyms = []
    for syn in labeled_synonyms(ingredient.get('synonyms')):
        if not is_resolving_synonym(syn):
            continue
        synonym_text = syn.get('synonym_text', '')
        if synonym_text and synonym_text not in synonyms:
            synonyms.append(synonym_text)

    # Statistics
    occurrence = occurrence_view(ingredient, counts_by_id, coverage)

    # Curation info
    curation_history = ingredient.get('curation_history', [])
    last_curated = ''
    curator = ''
    if curation_history:
        last_event = curation_history[-1]
        last_curated = last_event.get('timestamp', '')
        curator = last_event.get('curator', '')

    # Ingredient/mixture partonomy (#369). Keep the nested typed shape so the
    # published browser can distinguish local, external, and unmapped parts.
    components = ingredient.get('components') or []
    component_assertion = ingredient.get('component_assertion') or {}
    component_search = ' '.join(
        f"{component.get('component_name', '')} {component.get('component_id', '')}"
        for component in components
    ).strip()
    searchable = (
        f"{preferred_term} {ontology_label} {' '.join(synonyms)} {identifier}"
    ).lower()
    if ontology_id and ontology_id.lower() != identifier.lower():
        searchable = f"{searchable} {ontology_id.lower()}"
    if component_search:
        searchable = f"{searchable} {component_search.lower()}"
    for alias in [mim_id, *(ingredient.get('legacy_identifiers') or [])]:
        if alias.lower() not in searchable.split():
            searchable = f"{searchable} {alias.lower()}"

    # Create browser record
    record = {
        'id': identifier,
        'record_id': mim_id,
        'stable_url': stable_url,
        'legacy_identifiers': ingredient.get('legacy_identifiers') or [],
        'preferred_term': preferred_term,
        'mapping_status': mapping_status,
        'ontology_id': ontology_id,
        'ontology_label': ontology_label,
        'ontology_source': ontology_source,
        'mapping_quality': mapping_quality,
        'synonyms': synonyms,
        'synonym_count': len(synonyms),
        'content_vector': content_vector(ingredient),
        **occurrence,
        'last_curated': last_curated,
        'curator': curator,
        'source_file': source_file,
        'detail_page': f'records/ingredient/{slug_for(ingredient, Path(source_file))}.html',
        # Searchable text (for quick filtering)
        'searchable': searchable
    }
    if components:
        record['components'] = components
        record['component_assertion'] = component_assertion
    return record


def export_ingredients_to_json(
    ingredients_dir: Path,
    output_file: Path,
    membership_path: Path | None = None,
) -> dict:
    """Export all ingredient files to browser JSON.

    Args:
        ingredients_dir: Directory with individual ingredient files.
        output_file: Output JSON file path.
        membership_path: Optional path to culturemech_recipe_membership.tsv.

    Returns:
        Export statistics.
    """
    generated = export_time().isoformat()
    stats = {'total': 0, 'mapped': 0, 'unmapped': 0}
    resolved_membership = (
        membership_path
        if membership_path is not None
        else ingredients_dir.parent.parent / "mappings" / "culturemech_recipe_membership.tsv"
    )
    counts_by_id = membership_counts(resolved_membership)
    coverage = default_coverage(ingredients_dir.parent.parent)

    all_ingredients = []
    failures: list[str] = []

    # Process mapped ingredients
    mapped_dir = ingredients_dir / 'mapped'
    if mapped_dir.exists():
        for yaml_file in sorted(mapped_dir.glob('*.yaml')):
            try:
                ingredient = load_yaml(yaml_file)
                browser_record = extract_ingredient_for_browser(
                    ingredient,
                    f"mapped/{yaml_file.name}",
                    counts_by_id=counts_by_id,
                    coverage=coverage,
                )
                all_ingredients.append(browser_record)
                stats['total'] += 1
                stats['mapped'] += browser_record['mapping_status'] == 'MAPPED'
                stats['unmapped'] += browser_record['mapping_status'] == 'UNMAPPED'
            except Exception as e:
                failures.append(f"{yaml_file.name}: {e}")

    # Process unmapped ingredients
    unmapped_dir = ingredients_dir / 'unmapped'
    if unmapped_dir.exists():
        for yaml_file in sorted(unmapped_dir.glob('*.yaml')):
            try:
                ingredient = load_yaml(yaml_file)
                browser_record = extract_ingredient_for_browser(
                    ingredient,
                    f"unmapped/{yaml_file.name}",
                    counts_by_id=counts_by_id,
                    coverage=coverage,
                )
                all_ingredients.append(browser_record)
                stats['total'] += 1
                stats['unmapped'] += browser_record['mapping_status'] == 'UNMAPPED'
                stats['mapped'] += browser_record['mapping_status'] == 'MAPPED'
            except Exception as e:
                failures.append(f"{yaml_file.name}: {e}")

    if failures:
        console.print(f"[red]{len(failures)} record(s) could not be exported:[/red]")
        for f in failures:
            console.print(f"  [red]{f}[/red]")
        console.print("[red]Refusing to write a short catalog — it deploys to Pages "
                      "and nothing downstream would notice the gap.[/red]")
        sys.exit(1)

    identifiers = [row['record_id'] for row in all_ingredients]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Duplicate stable MIM IDs in browser catalog")

    # Create export data
    export_data = {
        'metadata': {
            'occurrence_count_coverage': {state: sum(r['occurrence_statistics_state'] == state for r in all_ingredients) for state in ('RECORDED', 'MEMBERSHIP', 'UNKNOWN', 'MISSING')},
            'generated': generated,
            'total_ingredients': stats['total'],
            'mapped_count': stats['mapped'],
            'unmapped_count': stats['unmapped'],
            'status_counts': {status: sum(r['mapping_status'] == status for r in all_ingredients)
                              for status in sorted({r['mapping_status'] for r in all_ingredients})},
            'version': '1.0.0',
            'content_profile': PROFILE,
        },
        'ingredients': all_ingredients
    }

    # Write JSON
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)

    return stats


@click.command()
@click.option(
    "--ingredients-dir",
    type=click.Path(exists=False),
    default=None,
    help="Directory with individual ingredient files (default: data/ingredients/)",
)
@click.option(
    "--output",
    type=click.Path(),
    default=None,
    help="Output JSON file (default: docs/data/ingredients.json)",
)
def main(ingredients_dir: str | None, output: str | None):
    """Export ingredients to browser-friendly JSON format."""
    # Set default paths
    if ingredients_dir is None:
        ingredients_dir_path = _project_root / "data" / "ingredients"
    else:
        ingredients_dir_path = Path(ingredients_dir)

    if output is None:
        output_path = _project_root / "docs" / "data" / "ingredients.json"
    else:
        output_path = Path(output)

    if not ingredients_dir_path.exists():
        console.print(f"[red]Ingredients directory not found: {ingredients_dir_path}[/red]")
        console.print("[yellow]Run 'just export-individual' first.[/yellow]")
        sys.exit(1)

    console.print("\n[bold]Browser Export: Ingredients → JSON[/bold]")
    console.print(f"Source: {ingredients_dir_path}")
    console.print(f"Output: {output_path}\n")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("Exporting...", total=None)

        stats = export_ingredients_to_json(ingredients_dir_path, output_path)

        progress.update(
            task,
            description=f"[green]Exported {stats['total']} ingredients[/green]"
        )

    console.print("\n[bold]Summary:[/bold]")
    console.print(f"  Total ingredients: {stats['total']}")
    console.print(f"  Mapped: {stats['mapped']}")
    console.print(f"  Unmapped: {stats['unmapped']}")
    console.print(f"\n[green]✓ Browser data written to: {output_path}[/green]")

    sys.exit(0)


if __name__ == "__main__":
    main()
