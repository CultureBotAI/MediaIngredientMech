# MediaIngredientMech

LLM-assisted curation system for media ingredient ontology mappings.

## Overview

MediaIngredientMech provides a structured workflow for curating media ingredient ontology mappings with full audit trails. It manages the ingredient records aggregated from media recipes in [CultureMech](https://github.com/CultureBotAI/CultureMech). The documentation build regenerates the [current mapping inventory](data/curated/ALL_INGREDIENTS.md), avoiding counts here that quickly become stale.

**Design stance — practically oriented.** An ingredient record denotes a specific
chemical someone can **order**. Where sources disagree about which form a recipe
means, MIM picks one by convention (preferring the term that carries the
commercial CAS) rather than splitting the record or retreating to a generic
term — while keeping every raw form as a resolvable synonym. See
[`MAPPING_SEMANTICS.md`](MAPPING_SEMANTICS.md) Section 3.

**Key Features:**
- Ingredient-centric data model with LinkML schemas
- Environmental context linking via ENVO ontology terms
- Interactive CLI for ontology mapping curation
- LLM assistance tracking in curation events
- Comprehensive validation (schema + ontology terms)
- Full audit trail for all curation actions
- YAML-based data storage with version control
- Cross-repository integration with CultureMech and CommunityMech

## Quick Start

### Installation

Development and CI use Python 3.13, pinned in `.python-version`. The broader
`requires-python` package metadata remains unchanged; CI uses one Python minor
for each test and validation job.

```bash
# Clone repository
git clone https://github.com/CultureBotAI/MediaIngredientMech.git
cd MediaIngredientMech

# Install with dev dependencies
just install

# Generate LinkML dataclasses
just gen-schema
```

### Use the Curated Corpus

```bash
# Validate the tracked curated records
just validate-all
```

The four former CultureMech collection writers are retired and fail closed
because they overwrote MIM-owned curation with lossy or incomplete aggregate
projections. Until the
replacement contracts in [#447](https://github.com/CultureBotAI/MediaIngredientMech/issues/447)
and [#449](https://github.com/CultureBotAI/MediaIngredientMech/issues/449) are
implemented, review upstream changes and apply scoped curated updates rather
than regenerating `data/curated/`.

### Curate Ingredients

```bash
# Create snapshot before curation
just snapshot

# Launch interactive curation CLI
just curate

# Generate progress report
just report
```

## Architecture

**Data Sources:**
- Tracked MIM ingredient collections and per-record YAML are the authoritative
  curated surfaces
- CultureMech aggregates are partial diagnostic inputs, not evidence of
  upstream absence and not overwrite-ready MIM records

**Schema:**
- `IngredientRecord`: Root class with mapping status, synonyms, curation history
- `OntologyMapping`: CHEBI/FOODON term mappings with quality ratings
- `CurationEvent`: Audit trail with LLM assistance tracking
- `EnvironmentContext`: ENVO-based environmental linking with relevance qualifiers
- `MappedIngredient`: Aggregated ingredient with environmental context annotations

**Workflow:**
1. Review upstream changes against the tracked MIM corpus
2. Apply scoped, provenance-recorded curation updates
3. Curate unmapped ingredients (sorted by occurrence count)
4. Validate ontology terms via OAK/OLS
5. Publish validated MIM artifacts and coordinate scoped downstream updates

## Project Structure

```
MediaIngredientMech/
├── src/mediaingredientmech/
│   ├── schema/              # LinkML schemas
│   ├── curation/            # Core curation logic
│   ├── validation/          # Schema & ontology validators
│   ├── export/              # Report generation
│   └── utils/               # YAML I/O, ontology client
├── data/
│   ├── curated/             # Working data (version controlled)
│   └── snapshots/           # Timestamped backups (excluded from git)
├── scripts/                 # CLI tools
├── tests/                   # Test suite
└── docs/                    # Documentation
```

## Mapping Semantics

Each ingredient has a permanent `mim_id` such as `MIM:0000001`, separate from its ontology or registry mapping `identifier`. See [Stable MIM IDs](docs/STABLE_MIM_IDS.md) for resolver URLs, historical aliases, and downstream migration guidance.

See [MAPPING_SEMANTICS.md](MAPPING_SEMANTICS.md) for predicate semantics (`skos:exactMatch` / `skos:closeMatch` / `skos:narrowMatch` / `skos:broadMatch`), the registry/identity row pattern pairing a permanent MIM ID with its existing `kgmicrobe.{ingredient,compound}:<mapping-slug>` target, common mistakes by Rule id, and the curator workflow when CI rejects a row in `mappings/ingredient_mappings.sssom.tsv`.

## Documentation

- [Record content filters](docs/record-content-profile.md) — searchable aliases, rejected-label provenance and mapping citation links on the ingredient cards
- [Curation Guide](docs/CURATION_GUIDE.md) - Step-by-step curation workflow
- [Role Curation Workflow](docs/ROLE_CURATION_WORKFLOW.md) - Media ingredient role assignment workflow
- [Schema Reference](docs/SCHEMA_REFERENCE.md) - Data model documentation
- [Environmental Context](docs/schema/environmental_context.md) - ENVO-based environmental linking
- [Workflows](docs/WORKFLOWS.md) - Common operations and integration
- [Mapping Semantics](MAPPING_SEMANTICS.md) - SSSOM predicate semantics and registry/identity row pattern
- [Stable MIM IDs](docs/STABLE_MIM_IDS.md) - Permanent record identity, resolver and consumer migration
- [Component Partonomy](docs/stock_components.md) - Typed has-part references, evidence, and validation
- [Causal Graph Contract](docs/CAUSAL_GRAPH_CONTRACT.md) - Ingredient mechanism graphs, active-species bridges, and links to sibling Mechs
- [MIM KGX Export](docs/KGX_EXPORT.md) - Standalone ingredient graph with mappings, roles, components, and provenance
- [Reviewed MIM SSSOM](docs/SSSOM_RELEASE.md) - Supported mappings and a separate lossless review backlog
- [Historical MIM graph release review](reports/semantic_review_20260921/resolution/README.md) - Published 2026-09-21 snapshot, its validated counts, and scientific backlog

## Development

```bash
# Run tests with coverage
just test-cov

# Format code
just format

# Lint code
just lint

# Run all quality checks
just check
```

## Deep Research Provider Triage

The provider workflow mirrors public DisMech while targeting ingredient
curation. `identity_mapping` emphasizes exact salts, hydrates, mixtures,
formulations, CAS-RN provenance, and ontology semantics; `functional_roles`
emphasizes context-specific roles in culture media.

```bash
just deep-research-providers
just deep-research-providers functional_roles
just deep-research-provider claude_code identity_mapping
just research-ingredient falcon mapped yeast_extract --dry-run
```

The command ranks providers separately for discovery, synthesis, and
verification, including credential/CLI availability, cost, speed, and source
coverage. Research reports remain proposals until their exact identity and
evidence are validated.

## License

Project-authored data, records, annotations, mappings, data exports and narrative
documentation are licensed under [CC BY 4.0](LICENSE-DATA). Project-authored
code, scripts, tests, schemas and website templates are licensed under
[BSD-3-Clause](LICENSE-CODE). See [LICENSE](LICENSE) for scope and attribution.

Third-party material retains its own licenses and notices. Preserve upstream
attribution and source-specific terms when redistributing a record or subset.
Previously released material remains available under its original license.
