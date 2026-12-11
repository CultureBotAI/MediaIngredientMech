# Current reviews and the immutable migration proof

Issue [#1325](https://github.com/CultureBotAI/MediaIngredientMech/issues/1325)
separates two required checks. The historical administrative ID migration keeps
its complete original proof and science. An ordinary current mapping/companion
review covers the actual endpoint, including every current external row and its
exact owner and evidence. Neither check confers new scientific approval.

The default release recipe checks the frozen December selection. Candidate CI
also checks the explicitly selected December 8 mapping and companion reviews.
The current route is `mediaingredientmech.validation.reviewed_export_route`.

After authentic ordinary mapping and companion reviews have been saved, and the
external products exported through their existing native producer, run:

```bash
just qc-current-reviewed-sssom \
  path/to/current-mapping-review.json path/to/current-companion-review.json \
  /absolute/path/to/pinned-historical-root FULL_REVIEWED_HISTORICAL_COMMIT \
  output/current-reviewed-sssom
```

The historical root must be a distinct, disjoint Git checkout at that exact
full commit. Prepare it explicitly using ordinary Git clone/checkout in owned
persistent storage, retaining complete history for the original proof. Do not
fabricate a `.git`, relabel another working tree, use `--last`, copy dirty inputs,
or derive authority from an unreviewed manifest. Review the revision/root pin
independently. The gate creates no clone, alters no branch and performs no fetch.

The gate checks all tracked historical bytes and modes against actual Git blobs,
including literal symlink targets without following them; untracked historical
ingredient additions remain subject to the native complete-inventory proof.
It then invokes the unchanged native `identity_projection --root ... --check`,
and rechecks the pinned checkout after current review validation. An index,
HEAD, byte, mode, alias or proof discrepancy is a refusal, never a new baseline.
The original native checker still refuses changed science or fabricated mint
inventory even if someone commits those changes and supplies the new SHA.

The ordinary route requires an explicit paired companion review, the complete
current canonical SSSOM, native full-row evidence, current owner hashes and the
existing native companion claims. A projected header cannot use this route.
Removing only that header cannot turn its inherited decision proof into new
ordinary science. Historical context may remain evidence context, but a selected
decision that declares projection still needs the projection route. Rehashing
payloads or choosing `ordinary` is not scientific approval.

Export companion products through `mediaingredientmech.export.ingredient_bundle`.
The standalone SSSOM exporter checks the paired companion before packaging the
supported mappings and their separate backlog. Graph, freshness, source identity
and consumer checks apply to their respective products.

## Native review currentness

Native `record_review.save_review` requires an unsaved working-tree review's
recorded HEAD and exact inputs before publication. Do not silently restamp a
worker's report after a code commit. Save it at its genuine original bound root,
or have its authors explicitly inspect/reassess and bind the successor.

Already-saved review pairs preserve their original provenance. The adoption and
source-identity native admission code separately verifies every declared current
input, required context/payload/policy digest, exact target and disposition.
A code-only successor does not by itself erase unchanged science; a changed
declared code/policy/context input does invalidate that currentness condition.
Computational producer manifests have their own revision/runtime bindings and
must be rebuilt natively when stale. This routing gate neither changes those
rules nor transfers scientific approval to changed bytes.

KG-Microbe's stable/source candidate adapter remains a separate prerequisite.
An older consumer's capability refusal is expected safety behavior, not proof of
compatibility. No KG rebuild or production promotion is authorized here.

## Explicit December successor selection

The default release recipe still selects the frozen December review. A candidate
can select `reports/successor_sssom_20261208/mapping-review.json` explicitly.
The producer verifies the historical release and its withdrawals, the native
ordinary review of the complete current canonical source, and the paired
`companion-review.json`. A plain companion must retain the original claim
identities. When a scoped mapping is held, use the native retained-obligations
contract to account for its original dependent claims.

For a historical canonical payload whose owner changed status or preferred
label, an ordinary review can declare
`"owner_resolution": "registered-permanent-withholds/v1"`. It must pin both
ID ledgers and every current ingredient file through its inputs and record
inputs. The full registry must validate. A withheld row then resolves by its
permanent subject. Every supported row requires the current MAPPED owner and
its exact preferred label. All rows still require complete payload and owner
evidence and current input hashes.

Place `policy-review.json` in the review directory and declare it and
`MAPPING_SEMANTICS.md` in the mapping review's inputs. Its
`previous_policy_sha256`, `current_policy_sha256`, `reviewer` and
`assessment` record the actual policy review. Only after the independent
current and companion assessments, add `release-selection.json` in the same
directory. Its object has five fields, `kind` (`mim-reviewed-successor/v1`),
`source_sha256`, `mapping_review_sha256`, `companion_review_sha256` and
`policy_review_sha256`. Review the binding and ordinary decisions in the same
publication workflow. The pins establish which reviewed bytes to use.

Run the ordinary native export and current paired QC above, then validate the
standalone candidate package from its clean composed commit:

```bash
just package-reviewed-sssom output/successor-sssom reports/successor_sssom_20261208/mapping-review.json
uv run --frozen python -m mediaingredientmech.export.sssom_release_package \
  --output output/successor-sssom --review reports/successor_sssom_20261208/mapping-review.json --validate-only
```

The package preserves the historical alias-to-permanent-ID lookup. Its manifest
records the current review and policy bindings, as well as the supported-key
comparison with December. The package has its own review selection scope.
