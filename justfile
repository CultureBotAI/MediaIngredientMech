# MediaIngredientMech justfile
# Run `just` to see all available commands

set dotenv-load := true

# Pass recipe arguments to bash as "$@", so quoted arguments keep their quoting.
# Needed by `new-history`, whose --summary/--details are prose; plain `{{args}}`
# interpolation splits them on whitespace. No existing recipe uses $1/$@, so
# enabling this changes nothing else.
set positional-arguments := true

# Validate immutable structured review bundles and their adoption contract.
check-record-reviews:
    uv run python scripts/record_review.py check

test-record-reviews:
    uv run --with pytest --with pytest-cov python -m pytest tests/test_record_review_contract.py --no-cov -q

research_dir := "research"
templates_dir := "templates"

# Shared tooling lives in the culturebotai-claw checkout. Override CLAW_SRC when
# claw is not the default sibling directory — CI checks it out elsewhere.
claw_src := env_var_or_default("CLAW_SRC", "../culturebotai-claw/src")
claw_root := parent_directory(claw_src)

# Fail loudly when a shared claw module is missing, rather than running on and
# producing an empty or wrong result. A skip-when-missing variant of this check
# is exactly what let a vendored-sync job pass while verifying nothing
# (CultureMech#112 lane).
_require-claw module:
    #!/usr/bin/env bash
    set -euo pipefail
    if [ ! -d "{{claw_src}}/{{module}}" ]; then
      echo "error: shared module '{{module}}' not found under '{{claw_src}}'." >&2
      echo "Set CLAW_SRC to the src/ directory of a culturebotai-claw checkout." >&2
      exit 1
    fi

# Default recipe - list all commands
default:
    @just --list

# Install package and dependencies
install:
    pip install -e ".[dev]"

# Generate LinkML dataclasses from schema
gen-schema:
    mkdir -p src/mediaingredientmech/datamodel
    gen-python src/mediaingredientmech/schema/mediaingredientmech.yaml > src/mediaingredientmech/datamodel/mediaingredientmech.py

# Validate schema syntax
validate-schema:
    linkml-validate --schema src/mediaingredientmech/schema/mediaingredientmech.yaml

# Retired compatibility target. This deliberately exits non-zero before any I/O;
# it remains named so old automation gets an actionable #453 error instead of an
# unknown-recipe failure. There is no supported bulk importer today.
import-data:
    @echo "error: CultureMech bulk import is retired; no files were read or written (#453)." >&2
    @exit 2

# Validate all data against schema (both collection and individual files)
validate-all:
    uv run --frozen python scripts/validate_all.py --mode both

# Strict closed-schema validation: in-process LinkML validator with
# JsonschemaValidationPlugin(closed=True) so unknown fields are flagged.
# Walks data/ingredients/{mapped,unmapped} and data/curated by default.
# Emits a categorized TSV (reports/instance_validation_failures.tsv) and
# exits non-zero if any ERROR rows were produced.
validate-strict *args:
    uv run --frozen python scripts/validate_strict.py {{args}}

# Inventory YAML-writing scripts under scripts/ and the central curation /
# utils packages. Records whether each writer validates before writing
# and whether it appends a curation_history event. Output:
# reports/pipeline_writers_audit.tsv. Useful for tracking adoption of
# write_validated_ingredient + record_curation_event over time.
audit-writers:
    uv run python scripts/audit_writers.py --out reports/pipeline_writers_audit.tsv

# Verify literature snippets in evidence claims appear verbatim in cached
# PubMed abstracts. Set CLAW_ROOT to a clean Claw checkout at this worktree's
# scripts/.vendored_canon_ref; the runner requires that immutable revision.
# Inputs and reports stay in this active MIM worktree. Quote mismatches exit 2;
# CI also uses --strict for unsupported sources and missing caches. Claw #687.
qc-evidence:
    uv run --frozen python scripts/run_shared_evidence_validator.py

# Fetch missing PubMed abstracts referenced by MIM evidence claims.
# Polite (3 req/s, 10 with NCBI_API_KEY env var).
fetch-pubmed *args:
    uv run python {{claw_root}}/scripts/fetch_pubmed_abstracts.py {{args}}

# Validate mappings/ingredient_mappings.sssom.tsv against structural
# invariants (Rule A: auto-classifier token-overlap gate). Rejects are
# written to mappings/needs_curator_review.tsv. Exits 2 on violation
# (CI blocking). See ../culturebotai-claw/.claude/plans/now-focus-on-culturemech-piped-shell.md.
# Stamp the SSSOM header with the newest row mapping_date, which is what Rule G
# requires. Row writers append without touching the header, so a curation batch
# leaves it behind and qc-sssom blocks until this runs (#602).
bump-sssom-header *ARGS:
    uv run --frozen python scripts/bump_sssom_header.py {{ARGS}}

qc-sssom:
    uv run --frozen python scripts/validate_sssom_invariants.py

# Check the actual selected KG-Microbe tables in a reproducible release build.
qc-release-sssom ontologies checksums sssom rejects:
    uv run --frozen python scripts/validate_sssom_invariants.py "$3" --pinned-ontologies "$1" "$2" --reject-tsv "$4"

# Export the complete explicit MIM ingredient graph into a new directory.
export-kgx output="output/mim-kgx":
    uv run --frozen python -m mediaingredientmech.export.kgx --output "$1"

# Release only assertions with a current, content-bound positive review.
# Unsupported claims and full source payloads are preserved in a separate backlog.
export-supported-kgx report output="output/mim-supported-kgx":
    uv run --frozen python -m mediaingredientmech.export.supported_kgx --root . --report "$1" --output "$2"

# Check both exact reviewed selection and complete preservation of excluded claims.
qc-supported-kgx report output="output/mim-supported-kgx":
    uv run --frozen python -m mediaingredientmech.export.supported_kgx --root . --report "$1" --output "$2" --validate-only

# Standalone reviewed mappings with complete dispositions and a separate backlog.
export-reviewed-sssom report="reports/stable_ids_1265_20261108/mapping-review.json" output="output/mim-reviewed-sssom":
    uv run --frozen python -m mediaingredientmech.export.reviewed_sssom_release --root . --review "$1" --output "$2"

qc-reviewed-sssom report="reports/stable_ids_1265_20261108/mapping-review.json" output="output/mim-reviewed-sssom":
    uv run --frozen python -m mediaingredientmech.validation.frozen_release_proof
    uv run --frozen python -m mediaingredientmech.export.reviewed_sssom_release --root . --review "$1" --output "$2" --validate-only
    uv run --frozen python scripts/validate_reviewed_sssom_schema.py "$2"

# Immutable source intake and complete native source-binding review (#1453).
# Uses a new output directory; never mutates an active campaign or MIM records.
culturemech-intake *args:
    uv run --frozen python -m mediaingredientmech.intake.culturemech "$@"

# Package a reviewed selection locally. Publication is a separate operation.
package-reviewed-sssom output report="reports/stable_ids_1265_20261108/mapping-review.json":
    uv run --frozen python -m mediaingredientmech.export.sssom_release_package --output "$1" --review "$2"

# New ordinary current reviews still replay the immutable historical proof (#1325).
# This does not select a review, create a historical root or export products.
qc-current-reviewed-sssom report companion historical_root historical_revision output:
    uv run --frozen python -m mediaingredientmech.validation.reviewed_export_route --route ordinary --review "$1" --companion-review "$2" --historical-root "$3" --historical-revision "$4"
    case "$1" in reports/successor_sssom_20261208/mapping-review.json) module=reviewed_sssom_release ;; *) module=reviewed_sssom ;; esac; uv run --frozen python -m "mediaingredientmech.export.$module" --root . --review "$1" --output "$5" --validate-only
    uv run --frozen python scripts/validate_reviewed_sssom_schema.py "$5"

# Separate reviewed source identities; inspection is not scientific approval.
inspect-source-bindings review:
    uv run --frozen python -m mediaingredientmech.export.source_bindings --root . --review "$1" --inspect

export-source-bindings review output:
    uv run --frozen python -m mediaingredientmech.export.source_bindings --root . --review "$1" --output "$2"

qc-source-bindings review output:
    uv run --frozen python -m mediaingredientmech.export.source_bindings --root . --review "$1" --output "$2" --validate-only

# Exact native administrative adoption; each earlier review gate remains required.
adoption-inspect request:
    uv run --frozen python -m mediaingredientmech.curate.stable_id_adoption inspect --root . --request "$1"

adoption-prepare request stage operational_policy:
    uv run --frozen python -m mediaingredientmech.curate.stable_id_adoption prepare --root . --request "$1" --stage "$2" --operational-policy "$3"

# Dry-run unless the caller explicitly supplies --apply as the final argument.
adoption-apply stage acceptance receipt *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run --frozen python -m mediaingredientmech.curate.stable_id_adoption apply --root . --stage "$1" --acceptance "$2" --receipt "$3" "${@:4}"

adoption-verify stage receipt:
    uv run --frozen python -m mediaingredientmech.curate.stable_id_adoption verify --root . --stage "$1" --receipt "$2"

# Full canonical candidate installation only; ordinary supported export is separate (#1335).
stable-sssom-generate claw kg adoption_stage adoption_receipt output:
    uv run --frozen python -m mediaingredientmech.curate.stable_sssom_publication generate --root . --claw-root "$1" --kg-root "$2" --adoption-stage "$3" --adoption-receipt "$4" --stage "$5"

stable-sssom-inspect request:
    uv run --frozen python -m mediaingredientmech.curate.stable_sssom_publication inspect --root . --request "$1"

stable-sssom-prepare request stage:
    uv run --frozen python -m mediaingredientmech.curate.stable_sssom_publication prepare --root . --request "$1" --stage "$2"

# Dry-run unless the caller explicitly supplies --apply; never copy the TSV alone.
stable-sssom-apply stage acceptance receipt *args:
    #!/usr/bin/env bash
    set -euo pipefail
    uv run --frozen python -m mediaingredientmech.curate.stable_sssom_publication apply --root . --stage "$1" --acceptance "$2" --receipt "$3" "${@:4}"

stable-sssom-verify stage receipt:
    uv run --frozen python -m mediaingredientmech.curate.stable_sssom_publication verify --root . --stage "$1" --receipt "$2"

# UNIFIED_INGREDIENT_MAPPING.tsv is built by claw from MIM's records plus
# CultureMech's recipes and committed here. Nothing recorded what it was built
# from, so it went three weeks and forty PRs stale unnoticed (#359) and ended up
# disagreeing with the SSSOM about record identity (#624). A rebuild needs three
# checkouts, but staleness is visible from MIM alone: the snapshot is stale
# exactly when data/ingredients has moved since it was built. The check is a
# drift budget, not absolute freshness: failing on a single edited record would
# red-light every curation PR, and the only remedy needs three checkouts (#654).
# Pass --max-drift to change the budget.
#
# Fail if the unified snapshot has drifted past its budget (25 records)
check-unified-freshness:
    uv run --frozen python scripts/check_unified_freshness.py --check

# Reject known bad IDs even if an older builder regenerated and stamped them.
check-unified-rejections:
    uv run --frozen python scripts/check_unified_rejections.py

# Record what the snapshot was built from. Run after rebuild-unified.
stamp-unified-freshness:
    uv run --frozen python scripts/check_unified_freshness.py --stamp

# Rebuild the snapshot. Needs CultureMech, MIM and claw checked out as siblings
# and claw's own virtualenv: the builder imports kg_microbe_fleet, which pulls
# in python-dotenv that MIM's venv does not carry. Stamp and commit both files.
#
# The roots go in the environment as well as on the command line: claw resolves
# them through kg_microbe_fleet.roots, which raises MechRootError when
# CULTUREMECH_ROOT is unset even if --culturemech was passed. Each line is its
# own shell, so a failed build aborts the recipe before the stamp -- which
# matters, because stamping an artifact the build never rewrote records the stale
# file as current (#699).
rebuild-unified CLAW="../../KG-Hub/KG-Microbe/culturebotai-claw" CULTUREMECH="../CultureMech" OUTPUT="UNIFIED_INGREDIENT_MAPPING.tsv":
    CULTUREMECH_ROOT="$(cd {{CULTUREMECH}} && pwd)" MEDIAINGREDIENTMECH_ROOT="$(pwd)" \
        {{CLAW}}/.venv/bin/python {{CLAW}}/scripts/build_unified_ingredient_mapping.py \
        --culturemech {{CULTUREMECH}} --mim . \
        --output {{OUTPUT}} --format tsv
    just check-unified-rejections
    just stamp-unified-freshness

# A merged raw label survives only as a synonym on its target, and merges add no
# SSSOM row — so before #229 `D-lactate` resolved to UNMAPPED_0654 and, after the
# merge, to nothing. reconcile/roundtrip/duplicate-ids were all green throughout:
# they cannot see the published surface. Exits 2. Issue #229.
#
# Fail if a raw label MIM knows is unresolvable from docs/data/
qc-flat-coverage:
    uv run --frozen python scripts/check_flat_export_coverage.py

# Read-only stable identity inventory; supply a full trusted base for history.
qc-stable-ids base="":
    uv run python scripts/validate_stable_ids.py {{if base != "" { "--require-history --base " + quote(base) } else { "" }}}

# `identifier` is a semantic identity, not a unique record address. Reviewed
# families may share one, but a new or changed family still needs an explicit
# disposition — and an `{identifier: record}` lookup silently keeps whichever
# came last. #214 nearly attached merged synonyms to the wrong peptone record
# that way. Gate against baseline drift rather than asserting global uniqueness.
# Issue #218.
#
# Fail if a mapped identifier is duplicated beyond the tracked baseline
qc-duplicate-ids:
    uv run --frozen python scripts/audit_duplicate_identifiers.py --check

# The exported node id is a compatibility copy of identifier. Same-prefix drift
# means a Section 3 identity repair corrected the record without correcting the
# downstream node id; cross-prefix mismatches are reported for separate review.
# Issue #554.
#
# Fail if kg_microbe_node_id disagrees with identifier inside one CURIE prefix
qc-kg-microbe-node-ids:
    uv run --frozen python scripts/audit_kg_microbe_node_ids.py --check

# Validate recipe/mixture has-part semantics across the authoritative catalog.
# LinkML validates one StockComponent at a time; this gate additionally checks
# local-vs-external reference scope, target labels, self/duplicate parts, and
# paired concentration values/units. OAK- and network-free. Issue #369.
qc-component-partonomy:
    uv run --frozen python scripts/validate_component_partonomy.py

schema_path := "src/mediaingredientmech/schema/mediaingredientmech.yaml"

# OBO-resolvable prefixes that linkml-term-validator's `sqlite:obo:` adapter
# can actually download/open. Engine A's --labels passes EVERY ontology_id to
# OAK, so a NON-OBO prefix (cas:, kgmicrobe.compound:, kgmicrobe.ingredient:,
# MICRO: — whose bbop-sqlite .db.gz does not exist / is a 0-byte stub) makes
# OAK attempt a futile S3 download and exit 1, crashing the whole recipe and
# blocking the Phase-2 `qc` promotion regardless of label correctness
# (PR #50 RISK). We pre-filter to these prefixes; everything else is left to
# Engine B (validate-products), which reports it SKIPPED_NO_ADAPTER /
# SKIPPED_EMPTY_ADAPTER instead of downloading. Keep in sync with the OBO
# entries of conf/id_label_targets.yaml `adapters` (MICRO is intentionally
# OMITTED here: sqlite:obo:micro is a 0-byte stub with no remote db).
obo_prefixes := "CHEBI FOODON NCIT MESH UBERON ENVO BTO PATO"

# id↔label gate (Engine A): verify ontology_label is the CANONICAL OBO label
# for ontology_id in one ingredient file. Fails (exit 1) on any label mismatch.
# The schema binds ontology_mapping/environmental_context so --labels fires.
# Skips (exit 0) a file whose ontology ids use a non-OBO prefix — Engine B
# (validate-products) covers those without triggering an OAK download/crash.
validate-terms FILE:
    #!/usr/bin/env bash
    set -uo pipefail
    if scripts/_engine_a_obo_safe.sh "{{FILE}}" "{{obo_prefixes}}"; then
        uv run linkml-term-validator validate-data "{{FILE}}" -s {{schema_path}} -t IngredientRecord --labels
    else
        echo "  - skipping Engine A (non-OBO prefix; covered by validate-products): {{FILE}}"
    fi

# Same, across every per-ingredient record file. NOTE: data/curated/*.yaml is
# intentionally excluded — those are collection/container docs
# (generation_date/total_count/ingredients:[...] or category/count/ingredients)
# not single IngredientRecords, so `-t IngredientRecord` would fail
# structurally. Engine B (validate-products, recursive walk) covers them.
# Records whose ontology_id uses a non-OBO prefix (cas:/kgmicrobe.compound:/
# MICRO:/…) are SKIPPED here to avoid OAK download crashes — Engine B handles
# them as SKIPPED_NO_ADAPTER/SKIPPED_EMPTY_ADAPTER.
validate-terms-all:
    #!/usr/bin/env bash
    set -uo pipefail
    rc=0
    skipped=0
    for file in data/ingredients/mapped/*.yaml data/ingredients/unmapped/*.yaml; do
        [ -e "$file" ] || continue
        if scripts/_engine_a_obo_safe.sh "$file" "{{obo_prefixes}}"; then
            uv run linkml-term-validator validate-data "$file" -s {{schema_path}} -t IngredientRecord --labels || rc=1
        else
            skipped=$((skipped+1))
        fi
    done
    echo "  - Engine A skipped $skipped file(s) with non-OBO ontology prefixes (covered by validate-products)"
    exit $rc

# id↔label gate (Engine B): verify (id,label) pairs in DATA PRODUCTS
# (SSSOM/CSV/review TSVs) correspond to the ontology. canonical_or_synonym
# for product surface labels. Exits 2 on any mismatch / unknown id.
validate-products:
    uv run python scripts/validate_id_label_correspondence.py -c conf/id_label_targets.yaml

# Baseline (non-failing): write a unified id↔label drift report across YAML
# data + products to reports/label_drift.tsv. Use before enforcing.
report-label-drift:
    uv run python scripts/validate_id_label_correspondence.py -c conf/id_label_targets.yaml --report reports/label_drift.tsv

# NOTE: the id↔label validator + its shared tests are governed byte-identically
# across the Mech repos. The old self-generated sha256 pin (verify-/refresh-
# validator-pin) was retired — it only compared a copy to a hash from the SAME
# repo, so every repo could pass while diverged. Drift is now caught by the
# `vendored-sync` CI job: scripts/check_vendored_sync.sh verifies this repo's
# applicable payloads against the CultureBotAI/culturebotai-claw manifest at
# the full commit in scripts/.vendored_canon_ref. To propagate a change, update
# the artifact and manifest in claw, merge, then coordinate the Mech pin bumps.

# NOTE: the shared LinkML module (mech_shared.yaml) is vendored byte-identical
# across the Mech repos (package-namespaced path per repo). Its self-generated
# sha256 pin (verify-/refresh-schema-pin) was retired — same self-referential
# flaw as the id-label pin. It is now covered by the same pinned claw manifest;
# the claw fleet audit verifies the coordinated commit and pin across all Mechs.

# Composite QC: schema validation + strict closed-schema check +
# evidence reference validation + SSSOM invariants.
# NOTE: id↔label enforcement (Phase 2) is now BLOCKING, but lives in the
# dedicated `label-correspondence` CI workflow (`just validate-products`), not
# here: it loads the OAK sqlite ontologies (CHEBI ~3.7GB etc.) and that workflow
# already caches them, whereas `qc` is meant to stay fast and OAK-free. Run
# `just validate-products` locally to reproduce the gate; `just report-label-drift`
# writes the full drift TSV. Engine A (`just validate-terms-all`) is a local-only
# LinkML cross-check (one validator process per record → too slow for CI).
qc: validate-all validate-strict qc-evidence qc-sssom qc-roundtrip qc-duplicate-ids qc-stable-ids qc-kg-microbe-node-ids qc-component-partonomy qc-flat-coverage check-instruction-refs check-curation-targets

# Section 3 makes a hydration state a distinct substance, but the id-label gate
# cannot see violations: its plausible waiver compares ontology_id against the
# TERM's own label, and hydrate names live in preferred_term. Measurement, not a
# gate — report-then-enforce. Issue #238.
#
# Report records whose label is a hydrate but whose term is not
report-hydrate-grounding *args:
    uv run python scripts/report_hydrate_grounding.py {{args}}

# Report whether the local ChEBI build is older than kg-microbe's
check-chebi-currency *args:
    # MIM grounds against a local semsql ChEBI and publishes to kg-microbe, so a
    # local copy older than kg-microbe's makes real upstream terms fail to
    # resolve — and validate-products then calls them ID_OUT_OF_RANGE, wording
    # that invites deleting a valid mapping. Six real terms were demoted that way
    # in #193. Advisory and local-only: the OAK cache is a multi-GB developer
    # artifact CI does not have. Issue #197.
    uv run python scripts/check_chebi_currency.py {{args}}

# Check active material identifiers against the reviewed catalog and source receipts.
check-membership-identifiers *args:
    uv run --frozen python scripts/check_membership_identifier_coverage.py {{args}}

# Rebuild the CultureMech membership edge list from an occurrence table
build-membership occurrences="../CultureMech/output/ingredient_occurrences.tsv":
    #!/usr/bin/env bash
    set -euo pipefail
    # Regenerate `{{occurrences}}` first with `just aggregate-all-ingredients`
    # in CultureMech — it is gitignored output, not a checked-in artifact.
    #
    # The result IS checked in: the point of publishing it is that a consumer
    # can answer "which recipes use this ingredient?" without a CultureMech
    # checkout. Re-running is deterministic, so a rebuild against an unchanged
    # tree produces no diff.
    if [ ! -f "{{occurrences}}" ]; then
      echo "error: {{occurrences}} not found." >&2
      echo "Run 'just aggregate-all-ingredients' in CultureMech first." >&2
      exit 1
    fi
    uv run --frozen python scripts/build_culturemech_membership.py \
        --occurrences "{{occurrences}}"

# Re-download the local ChEBI build that validate-products grounds against
refresh-chebi:
    #!/usr/bin/env bash
    set -euo pipefail
    # Check FIRST. The semsql build MIM consumes lags ChEBI itself, so being
    # behind often cannot be fixed by downloading — at the time of writing the
    # local and published builds are both 252 while kg-microbe is on 253. This
    # recipe used to delete 4.7 GB to discover that.
    if ! uv run python scripts/check_chebi_currency.py --strict; then
      echo ""
      echo "Refresh anyway? Only worth it if the message above says a refresh WOULD help."
      echo "Re-run with FORCE=1 to proceed: FORCE=1 just refresh-chebi"
      [ "${FORCE:-}" = "1" ] || exit 1
    fi
    # Resolve the cache through pystow, as oaklib does — deriving it from $HOME
    # deletes the wrong path for anyone with PYSTOW_HOME set, while reporting
    # success.
    db="$(uv run python -c 'import pystow,pathlib;print(pathlib.Path(pystow.module("oaklib").base)/"chebi.db")')"
    before="$(uv run python -c 'import sys;sys.path.insert(0,"scripts");from check_chebi_currency import local_release;from pathlib import Path;print(local_release(Path("'"$db"'"))[0])')"
    echo "Local build is release ${before}. Removing ${db} and its .gz to force a re-download."
    rm -f "$db" "$db.gz"
    echo "Priming the cache (~760 MB)..."
    uv run python -c "from oaklib import get_adapter; a=get_adapter('sqlite:obo:chebi'); print(' primed:', a.label('CHEBI:15377'))"
    after="$(uv run python -c 'import sys;sys.path.insert(0,"scripts");from check_chebi_currency import local_release;from pathlib import Path;print(local_release(Path("'"$db"'"))[0])')"
    echo "Local build is now release ${after}."
    if [ "$before" = "$after" ]; then
      echo "" >&2
      echo "The re-download produced the SAME release (${after}). The lag is upstream of MIM;" >&2
      echo "no further downloading will change it. See #197." >&2
      exit 1
    fi
    uv run python scripts/check_chebi_currency.py

# Assert every curation-target pathspec still matches at least one tracked file
check-curation-targets *args:
    # The curation-history advisory COUNTS matches and never asserts, so a spec
    # matching nothing yields 0 and reads exactly like "this PR changed no
    # records" — the check looks healthiest when it has stopped working.
    # `data/custom/*.yaml` matched zero tracked files for its whole life (#180).
    # Issue #181.
    uv run --frozen python scripts/check_curation_targets.py {{args}}

# Flag skills/commands/prompts naming recipes or paths that no longer exist
check-instruction-refs *args:
    # Agent-instruction files are executable in practice: an agent reads them and
    # does what they say, so when they drift they fail silently rather than
    # loudly. .claude/commands/ground-or-propose-ingredient.md kept recommending
    # the export/aggregate pairing that silently reverted 55 curation events long
    # after it was identified (#148), and needed correcting twice because a human
    # happened to notice. This is the mechanical version. Issue #185.
    uv run --frozen python scripts/check_instruction_refs.py {{args}}

# Assert what the CI roundtrip job does: filename case, curated <-> per-record round trip, index and visualization currency
qc-roundtrip:
    #!/usr/bin/env bash
    set -euo pipefail
    # Case-exact record filenames first, as CI checks them first (#352, #813):
    # a case-only rename is invisible to `git status` on macOS and otherwise
    # surfaces later as a "stale" visualization. --case-only, because a new or
    # deleted record that is not staged yet is normal locally and cannot occur
    # in CI's pristine checkout, which runs the strict mode (#864).
    uv run --no-project python scripts/check_record_filename_case.py --case-only
    # A per-record edit must not be silently reverted by the next
    # `just export-individual`, which projects the collection OVER the per-record
    # tree. Aggregates into a temp dir rather than data/collections/: comparing
    # against that committed artifact is what let this drift for months -- it was
    # last regenerated in March 2026, so the check kept passing while 55 curation
    # events sat unreconciled (#148).
    tmp="$(mktemp -d)"
    trap 'rm -rf "$tmp"' EXIT
    # Aggregate diagnostics are NOT discarded: a per-record file it cannot load
    # names itself here. (It now also exits 1 and writes nothing rather than
    # dropping the record silently -- see #172 -- but the diagnostic is still
    # what tells you WHICH file.)
    uv run --frozen python scripts/aggregate_records.py \
        --ingredients-dir data/ingredients --output-dir "$tmp"
    uv run --frozen python scripts/verify_roundtrip.py \
        --original-dir data/curated --aggregated-dir "$tmp"
    # The same byte-level assertion the qc-roundtrip workflow makes, so this
    # recipe also catches serialization drift (key order, quoting, line
    # wrapping) that verify_roundtrip cannot see.
    #
    # Exported into a COPY, for two reasons. (1) This is a check; it must not
    # rewrite 2,257 working-tree files as a side effect, or a failure would
    # already have clobbered the very per-record edits the error tells you to
    # save. (2) CI can compare with `git status` because actions/checkout gives
    # it a pristine tree; locally that measures divergence from HEAD, not
    # "did export change anything" — so uncommitted per-record work would fail
    # this check even right after `just sync-curated` made everything agree.
    tree="$(mktemp -d)"
    trap 'rm -rf "$tmp" "$tree"' EXIT
    cp -R data/ingredients/. "$tree/"
    uv run --frozen python scripts/export_individual_records.py \
        --input-dir data/curated --output-dir "$tree" >/dev/null
    if ! diff -r -q data/ingredients "$tree"; then
      echo "" >&2
      echo "error: exporting data/curated does not reproduce data/ingredients." >&2
      echo "The per-record tree is not a clean projection of the collection." >&2
      echo "If the per-record files are the ones you meant to keep, run" >&2
      echo "'just sync-curated' to write them back into data/curated/." >&2
      echo "(Nothing was modified — the export above went to a scratch copy.)" >&2
      exit 1
    fi
    # The other assertions the CI roundtrip job makes, so a record change
    # that passes this recipe does not then fail CI (#810, #744). Indexes are
    # regenerated into a scratch directory and compared, never written in place.
    idx="$(mktemp -d)"
    trap 'rm -rf "$tmp" "$tree" "$idx"' EXIT
    uv run --frozen python scripts/generate_index_files.py --output-dir "$idx" >/dev/null
    stale=0
    for f in "$idx"/*; do
      if ! cmp -s "$f" "data/curated/$(basename "$f")"; then
        echo "stale: data/curated/$(basename "$f")" >&2
        stale=1
      fi
    done
    if [ "$stale" -ne 0 ]; then
      echo "error: data/curated indexes are stale — run 'just export-indexes' and commit the result." >&2
      exit 1
    fi
    uv run --frozen python scripts/check_visualization_currency.py --strict

# Write per-record edits BACK into data/curated/, then re-export to a fixed point
sync-curated:
    #!/usr/bin/env bash
    set -euo pipefail
    # The missing half of the round trip, and the remediation when qc-roundtrip
    # goes red because a script edited data/ingredients/ directly.
    # apply-role-research-results now runs this itself (#171), so this recipe is
    # for hand edits and for any future writer that forgets to.
    #
    # `sync-individual` is NOT this: it runs export FIRST, overwriting the
    # per-record edits with the collection. (`aggregate-collections` was removed
    # in #169 — it wrote data/collections/, which nothing reads.)
    #
    # The re-export is not redundant. The collection does not carry
    # `discussions`, so the exporter re-attaches it at the END of the record,
    # swapping its position with any field edited after kgscan wrote it. Content
    # is identical either way, but the gate compares bytes -- without the
    # re-export a curator who edited one of the discussions-bearing records would
    # run sync-curated, see qc-roundtrip still fail, and have nothing left to try.
    #
    # The diff is proportional to the change: the aggregator emits records in
    # the existing collection's order (see _order_like in
    # scripts/aggregate_records.py). It did NOT always — it used filename order,
    # so an unchanged tree rewrote ~9,500 lines and a one-record change arrived
    # unreviewable. If you ever see a diff that size again, that ordering has
    # regressed; do not wave it through.
    uv run python scripts/aggregate_records.py \
        --ingredients-dir data/ingredients --output-dir data/curated
    uv run python scripts/export_individual_records.py \
        --input-dir data/curated --output-dir data/ingredients

# Render per-ingredient HTML detail pages from data/ingredients/*.yaml
# into pages/ingredient/. Idempotent (skips fresh outputs); --force
# regenerates everything. See
# ../culturebotai-claw/docs/proposals/phase5_mkdocs_material_and_browser_parity.md
gen-ingredient-pages *args:
    uv run python src/mediaingredientmech/render_ingredient_pages.py {{args}}

# Launch interactive curation CLI
curate:
    uv run python scripts/curate_unmapped.py

# Generate curation progress report
report:
    uv run python scripts/generate_report.py

# `uv run` is load-bearing: invoked bare, gen-doc resolves to whatever is on
# PATH, which rewrites ~200 schema pages with pure template churn whenever that
# differs from the pinned linkml. Issue #219.
#
# Generate HTML documentation from schema
gen-docs:
    # PYTHONHASHSEED=0: linkml's doc generator iterates unordered sets, so
    # Python's per-process hash randomisation shuffles rows in the generated
    # class tables. Two consecutive runs on identical input differed in 12
    # files before this; with the seed fixed they are byte-identical (#481).
    # `--frozen` matches every other recipe -- it does NOT affect determinism
    # (verified: the churn reproduced with it), it just stops gen-docs
    # re-resolving the lock as a side effect of building docs.
    PYTHONHASHSEED=0 uv run --frozen --extra dev gen-doc --directory docs src/mediaingredientmech/schema/mediaingredientmech.yaml

# Export ingredients to browser JSON
export-browser:
    uv run python scripts/browser_export.py

# Generate UMAP visualization (docs/data/ingredient_umap.json)
generate-umap:
    uv run python scripts/generate_ingredient_umap.py

# Generate the sfdp force-directed layout (docs/data/ingredient_graph.json).
# NOT the same output as generate-umap: --method sfdp writes to the DEFAULT
# path unless --output names a .json, so running it without --output silently
# overwrites the pacmap artifact with a graph layout (#401).
generate-graph:
    uv run python scripts/generate_ingredient_umap.py \
      --method sfdp --output docs/data/ingredient_graph.json

# Both published visualizations, ~45s total
generate-visualizations: generate-umap generate-graph

# Do the published visualizations still name records that exist? (#401)
check-visualizations:
    uv run python scripts/check_visualization_currency.py --strict

# QC coverage dashboard (shared kg_microbe_qc generator in culturebotai-claw).
# Reads conf/qc_config.yaml; writes dashboard/index.html + coverage.png.
gen-qc-dashboard: (_require-claw "kg_microbe_qc")
    PYTHONPATH={{claw_src}} uv run python \
      -m kg_microbe_qc --config conf/qc_config.yaml --output dashboard

# Knowledge-gap scan (Europe PMC, free) via shared kg_microbe_kgscan in claw.
# Dry-run by default → reports/knowledge_gap_scan.{json,md}. Pass `--apply`
# (and e.g. --limit/--min-score) to seed Discussion(kind=KNOWLEDGE_GAP).
knowledge-gap-scan *args: (_require-claw "kg_microbe_kgscan")
    PYTHONPATH={{claw_src}} uv run python -m kg_microbe_kgscan \
      --config conf/kgscan_config.yaml {{args}}

# Was reachable from no recipe, so it only ran when a curator remembered — and
# #214 shipped six artifacts naming records it had just deleted. Issue #217.
#
# Regenerate the published backlog lists under docs/data/
export-lists:
    uv run python scripts/export_lists.py

# Regenerate the curated index artifacts under data/curated/:
#   {mapped,unmapped,all}_ingredients_index.{csv,json}
#   {MAPPED,UNMAPPED,ALL}_INGREDIENTS.md
#
# Same defect as export-lists above, found again in #380: reachable from no
# recipe and no CI job, so it ran only when a curator remembered — and it had
# already gone stale, still advertising `UNMAPPED_0434 | Marine broth 2216`
# after that record was promoted to a kgmicrobe.ingredient mint. Nine artifacts
# this time rather than six. Issue #217 is the same story for export-lists.
export-indexes:
    uv run python scripts/generate_index_files.py

# Build complete documentation site
build-docs: gen-docs export-lists export-indexes export-browser
    @echo "Documentation built in docs/"
    @echo "Open docs/index.html to view locally"

# Export collection files to individual YAML records
export-individual:
    uv run python scripts/export_individual_records.py

# `aggregate-collections` was REMOVED (#169). It ran the aggregator with no
# --output-dir, which defaulted to data/collections/ — a directory nothing in
# this repo reads. So it looked like it kept the collections in sync and did
# not, which is how 55 curation events sat unreconciled (#148). Use
# `just sync-curated` to write per-record edits back into data/curated/, or
# `just qc-roundtrip` to verify the two surfaces agree.

# Validate individual ingredient files only
validate-individual:
    uv run python scripts/validate_all.py --mode individual

# Run FutureHouse Falcon / deep-research-client against an ingredient record
research-ingredient provider status slug *args="":
    uv run --extra dev python scripts/research_ingredient.py \
        --provider {{provider}} \
        --status {{status}} \
        --slug {{slug}} \
        --template {{templates_dir}}/ingredient_mapping_research.md \
        --research-dir {{research_dir}} \
        {{args}}

# List available deep-research-client providers
research-providers:
    uv run --extra dev python scripts/research_ingredient.py --list-providers

# Check availability for one deep-research-client provider
research-provider provider:
    uv run --extra dev python scripts/research_ingredient.py --provider-status {{provider}}

# Non-billing provider checks; see docs/DEEP_RESEARCH_PROVIDERS.md.
deep-research-canary provider="all" *args="":
    uv run --extra dev python scripts/deep_research_contract.py {{provider}} {{args}}

# Rank providers for exact identity/mapping or medium-role evidence research.
deep-research-providers focus="identity_mapping" *args="":
    uv run --extra dev python scripts/deep_research_provider.py \
      --config conf/deep_research_provider.yaml --focus {{focus}} {{args}}

# Show one provider's focus-specific fit, capabilities, and availability.
deep-research-provider provider focus="identity_mapping" *args="":
    uv run --extra dev python scripts/deep_research_provider.py \
      --config conf/deep_research_provider.yaml --provider {{provider}} \
      --focus {{focus}} {{args}}

# Edison Scientific deep research (PaperQA3) for one ingredient record.
# target = slug (searched across mapped/ + unmapped/) or YAML path.
# Examples:
#   just research-ingredient-edison yeast_extract
#   just research-ingredient-edison soil --job literature-high
#   just research-ingredient-edison peptone --dry-run
research-ingredient-edison target *args="":
    uv run --extra dev python scripts/research_ingredient_edison.py \
        --target {{target}} \
        --template {{templates_dir}}/ingredient_mapping_research.md \
        --out-dir {{research_dir}}/ingredients \
        {{args}}

# Edison deep research for a batch of ingredients (JSON list of slugs/paths).
research-ingredient-edison-batch batch *args="":
    uv run --extra dev python scripts/research_ingredient_edison.py \
        --batch {{batch}} \
        --template {{templates_dir}}/ingredient_mapping_research.md \
        --out-dir {{research_dir}}/ingredients \
        {{args}}

# Step 7b — Edison deep research for the ROLE facets of one ingredient. Same
# runner as research-ingredient-edison but pinned to the role-research template
# and a separate output directory (research/ingredients/roles/) so identity-
# mapping and role-research runs never clobber each other.
# Examples:
#   just research-ingredient-roles-edison L-cysteine --dry-run
#   just research-ingredient-roles-edison Glucose --job literature-high
research-ingredient-roles-edison target *args="":
    uv run --extra dev python scripts/research_ingredient_roles_edison.py \
        --target {{target}} \
        {{args}}

# Step 7b — Edison role research for a batch of ingredients. Typically driven
# by the CultureMech prioritizer output (`prioritize_role_research_candidates.py`).
research-ingredient-roles-edison-batch batch *args="":
    uv run --extra dev python scripts/research_ingredient_roles_edison.py \
        --batch {{batch}} \
        {{args}}

# Retroactively backfill Edison provenance sidecars (no re-billing).
enrich-edison-response *args="":
    uv run --extra dev python scripts/enrich_edison_response.py {{args}}

# Step 7b — Apply role research results extracted from Edison output.
# Writes the per-record files AND syncs them back into data/curated/, so the two
# surfaces stay consistent and the next export cannot revert the roles (#171).
# Input: JSON batch emitted by CultureMech's `extract_roles_from_edison.py`.
# Writes rich RoleAssignments (with per-role confidence + evidence citations)
# to `data/ingredients/**/*.yaml`. Per-facet never-overwrite guard.
# Examples:
#   just apply-role-research-results reports/edison_role_extraction.json --dry-run
#   just apply-role-research-results reports/edison_role_extraction.json
apply-role-research-results batch *args="":
    uv run python scripts/apply_role_research_results.py {{batch}} {{args}}

# Score individual records by causal graph edge content and citation quality.
# Writes reports/causal_graph_readiness.tsv by default, ordered with the poorest
# graph-ready records first so role-evidence review can start at the top.
score-causal-graph-readiness *args="":
    uv run python scripts/score_causal_graph_readiness.py {{args}}

# Project data/curated/ onto the per-record tree, validate, and verify they agree
sync-individual:
    # Treats the COLLECTION as the source of truth, so it OVERWRITES anything
    # edited directly under data/ingredients/. `just sync-curated` is the
    # opposite direction and is what you want after a script edited per-record
    # files.
    just export-individual && just validate-individual && just qc-roundtrip

# Create snapshot of current data
snapshot:
    @timestamp=$(date +%Y%m%d_%H%M%S) && \
    mkdir -p data/snapshots/$$timestamp && \
    cp data/curated/*.yaml data/snapshots/$$timestamp/ && \
    echo "Snapshot created: data/snapshots/$$timestamp"

# Run tests
test:
    uv run --frozen --extra dev pytest tests/
    # Enforce the maintained package independently. Report all scripts without
    # coupling their legacy denominator to the package gate (issue #432).
    uv run --frozen --extra dev coverage report --include='src/mediaingredientmech/*' --fail-under=35
    uv run --frozen --extra dev coverage report --include='scripts/*'

# Run tests with coverage report
test-cov:
    uv run --frozen --extra dev pytest tests/ --cov=mediaingredientmech --cov-report=term-missing --cov-report=html

# Format maintained package code with Black. The legacy generated LinkML module
# is excluded in pyproject.toml; scripts/ enter this gate as they are promoted
# into the maintained CLI surface (issue #424).
format:
    uv run --frozen --extra dev black src/mediaingredientmech

# Verify formatting without modifying files.
format-check:
    uv run --frozen --extra dev black --check src/mediaingredientmech

# Lint maintained package code with Ruff.
lint:
    uv run --frozen --extra dev ruff check src/mediaingredientmech

# Type check maintained package code with mypy.
typecheck:
    # Claw hashes this module's source. Read the locked PyYAML implementation
    # for its types so the scientific contract keeps its original bytes.
    uv run --frozen --extra dev mypy --follow-untyped-imports src/mediaingredientmech/primary_mapping_methods.py
    uv run --frozen --extra dev mypy --exclude '^src/mediaingredientmech/primary_mapping_methods\.py$' src/mediaingredientmech

# Run all quality checks
check: lint format-check typecheck test

# Clean generated files
clean:
    rm -rf build/ dist/ *.egg-info htmlcov/ .pytest_cache/ .coverage
    find . -type d -name __pycache__ -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete

# Discussions / knowledge-gap browser (shared kg_microbe_discussions in claw).
gen-discussions-data: (_require-claw "kg_microbe_discussions")
    PYTHONPATH={{claw_src}} uv run python \
      -m kg_microbe_discussions --config conf/discussions_config.yaml --output app/discussions

# =============================================================================
# CURIE standard (docs/CURIE_STANDARD.md, issue #119)
# =============================================================================

# Regenerate the rename alias map from git history. Run after any record rename.
[group('QC')]
curie-aliases:
    uv run python scripts/build_curie_alias_map.py

# Normalise / resolve CURIEs on the command line.
#   just curie-check MIM:Tryptone CHEBI:15377
curie-check *CURIES:
    uv run python -m mediaingredientmech.curie --equivalent {{CURIES}}

# Re-verify every MICRO id used by the SSSOM against OLS4 (catches MicrO's
# malformed-IRI classes, which cannot be detected offline).
[group('QC')]
curie-verify-micro:
    uv run python scripts/verify_micro_ids.py

# Assert the published SSSOM satisfies the CURIE standard.
# Reads the artifact FIRST, then the normalizer's unit tests. Until #439 this
# recipe ran only the unit tests and opened no file, so it passed 19/19 green
# against a published set carrying 11 subjects that violate `_CURIE_RE`.
[group('QC')]
curie-validate:
    uv run python scripts/validate_published_curies.py
    uv run python -m pytest tests/test_curie_normalizer.py -q --no-cov

# =============================================================================
# Curation history (append-only provenance)
# =============================================================================
# Records which model, using which tool, changed what, why, and under which
# issue. One file per session per target under history/; never edited after
# write. See history/README.md. The schema is vendored at
# src/mediaingredientmech/schema/history.yaml; the scaffolder lives in claw.

# Scaffold a history record. Prints the path as its last stdout line.
#   just new-history --kind record --slug Tryptone \
#     --target-root data/ingredients/mapped --event EDIT --outcome changed \
#     --summary "..." --details "..." --model <model-id>
new-history *args:
    #!/usr/bin/env bash
    set -euo pipefail
    claw_src="${CLAW_SRC:-../culturebotai-claw/src}"
    if [ ! -d "$claw_src/kg_microbe_history" ]; then
      echo "new-history: kg_microbe_history not found under '$claw_src'." >&2
      echo "Set CLAW_SRC to the src/ directory of a culturebotai-claw checkout." >&2
      exit 1
    fi
    # "$@" not {{args}} — see `set positional-arguments` at the top of this file.
    # `uv run python`, not `python3`: bare python3 is whatever the machine puts
    # first on PATH, which need not be the project venv.
    PYTHONPATH="$claw_src" uv run python -m kg_microbe_history new "$@"

# Validate one history record, or a directory of them. Uses the VENDORED schema,
# so this works with no claw checkout — same as CI.
validate-history target="history":
    #!/usr/bin/env bash
    set -euo pipefail
    target="{{target}}"
    if [ -z "$target" ]; then
      echo "validate-history: empty target. Pass a record path or a directory." >&2
      exit 2
    fi
    if [ ! -e "$target" ]; then
      echo "validate-history: '$target' does not exist." >&2
      exit 2
    fi
    if [ -d "$target" ]; then
      if [ -z "$(find "$target" -name '*.yaml' -print -quit)" ]; then
        echo "No history records under '$target'."
        exit 0
      fi
      find "$target" -name '*.yaml' -print0 \
        | xargs -0 uv run linkml-validate \
            --schema src/mediaingredientmech/schema/history.yaml \
            --target-class HistoryRecord
    else
      uv run linkml-validate \
        --schema src/mediaingredientmech/schema/history.yaml \
        --target-class HistoryRecord "$target"
    fi

# Generate dense BAAI/bge-large-en-v1.5 text embeddings for all ingredient records
embed:
    python3 scripts/embed_records.py

# Project text embeddings with PaCMAP + PCA and render docs/text_map.html
embed-map: embed
    python3 scripts/embed_map.py
