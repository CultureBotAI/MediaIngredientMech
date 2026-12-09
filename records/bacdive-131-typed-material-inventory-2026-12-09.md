# Original typed fields for the 131 BacDive material proposals

All 131 selected catalogue label/CHEBI pairs occur in the frozen original
typed material fields. There are 75,440 label-and-ID agreements, zero
label-only cases and zero unobserved selected label/ID pairs. This is an
inventory observation. It grants no material identity review, source namespace
authority, production binding, graph assertion or release approval.

The complete [per-key table](../reports/bacdive_typed_inventory_131/material-counts.tsv),
[aggregate summary](../reports/bacdive_typed_inventory_131/summary.json),
[canary](../reports/bacdive_typed_inventory_131/canary.json) and
[cohort receipt](../reports/bacdive_typed_inventory_131/cohort.json) preserve
counts and material-only digests. All proposal memberships remain separate
from accepted source bindings; the latter remains zero.

## Counts and the counting unit

The native streaming reader traversed 99,392 top-level source records and the
unchanged ordinary material locator yielded 881,958 typed items. A **position**
means one `(top-level source record traversal ordinal, literal field path)`
visit yielded by `material_items`. A dict-valued block yields its single path;
a list-valued block yields the path plus its zero-based item index. Repeated
content at different positions counts separately. No content deduplication or
biological-record identifiers are used, and no position identifiers are
exported.

The union counter increments once for a position matching any selected literal
label or selected native ID. It counts 75,538 distinct original positions.
Because the 131 selected literal labels are distinct, the 75,440 label-and-ID
agreements count disjoint positions. No selected literal occurs with a missing
or different ID. Subtracting those 75,440 positions from the 75,538 union gives
**98 distinct original positions with a selected ID and a label outside the
union of the selected literals**.

For each selected key independently, an ID-only comparison means its native ID
matches while its own literal label does not. The **9,054 total is a sum of
per-key ID-only comparisons, not a distinct-position count**. One position can
contribute to an exact match for one key and ID-only for another. There are
131 distinct selected labels and 130 selected native IDs; `Salicin` and
`salicin` share `CHEBI:17814` and the same proposed MIM owner. They remain two
separate source keys. The counters do not normalize case, merge keys or infer
that other labels are chemical synonyms.

| Selected literal | Native ID | Label + ID | Label only | ID only |
|---|---|---:|---:|---:|
| Salicin | CHEBI:17814 | 2 | 0 | 8,954 |
| salicin | CHEBI:17814 | 8,887 | 0 | 69 |
| adenosine 5'-monophosphate | CHEBI:16027 | 4 | 0 | 18 |
| docosane | CHEBI:46050 | 1 | 0 | 1 |
| glutaric acid | CHEBI:17859 | 73 | 0 | 11 |
| methyl beta-D-xylopyranoside | CHEBI:74863 | 7,407 | 0 | 1 |

These six keys have more than one observed literal value for their ID. The
other 125 selected keys have only exact label-and-ID comparisons in this
scope. Zero selected catalogue entries are unobserved by literal, native ID or
exact pair. “Unobserved” is scoped to the ordinary typed utilization block,
not all possible fields in the provider dataset. Original int/string ID values
are compared exactly as the native material matcher does; no coercion of lists,
booleans or other types is introduced.

## Inputs and existing overlap

Selection comes from the existing 131 proposal rows, original outcome objects,
typed vocabulary and catalogue. All original proposal evidence hashes and
catalogue material hashes were reopened. The proposal manifest remains pinned
to `3c3eda8773483e50b539e39e3e1caf3246442006`; its historical/current owner
revisions are preserved in [selection.json](../reports/bacdive_typed_inventory_131/selection.json).
This inventory does not independently reassess those 131 owner identities.

The raw source on M5 is the existing
`kg-microbe-mim-1788-20261107/data/raw/bacdive_strains.json`, 784,112,058 bytes,
SHA-256 `57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2`.
The original catalogue SHA-256 is
`bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205`.
Both hashes were checked before each scan; the raw source was rehashed after
each scan. Source data stayed in place on M5.

Before scanning, ignore-independent filename/content searches covered the
relevant local BacDive records: native readback, owner-source review, final
source proposals, final reproduction, vocabulary producer and acetone follow-up.
The existing `bacdive-native-readback-2002/131-materials.json` reports catalogue
identities and native node presence, not these original typed-field counts.
The acetone receipt covers only one material. A bounded M5 filename search
over the KG project roots found no matching inventory/native locator file;
the M1 `.local/worktrees` and shared-record directory paths do not exist on M5.
GitHub PR searches for “BacDive 131” in MIM and KG-Microbe returned no matches.
These are explicit search bounds, not a claim that no other product exists.

## Native path, canary and persistence

The unchanged project code is KG commit
`42436b0c22edc3f5228f453d70ea84aceb00576a`. Its actual `material_items` and
`_native_records` functions were imported from the pinned project package.
All native Python file hashes are in the selection manifest; the import path
and runtime are in both receipts. A 2.2 MiB Git archive of project code and an
89 KiB material selection were staged under the isolated M5 record directory.
No large raw-data copy or scratch graph was created.

The existing M5 Python 3.10.11 environment supplied ijson 3.5.0. MIM-side helper
validation used the maintained Python 3.13 environment. No dependency was
installed or changed. The M5 imports produced existing Google Python-support
and pkg_resources deprecation warnings, retained in the terminal logs.

The same saved launcher ran `plan`, then exactly one material (`acetone`) as
the canary. Its on-disk receipt was reopened and verified before the cohort:
ten label/ID agreements, no label-only or ID-only cases, the complete source
denominator, exact source/helper/runtime pins and a nonempty persisted file.
The canary proves that streaming, exact matching and aggregate persistence
work for this one material; it does not prove multi-key semantics by itself.

The cohort helper validates that persisted canary before opening its native
record iterator. It then traverses the source once for all 131 keys and
verifies that the acetone result exactly matches the canary. No native writer
or source-admission API is called. The aggregate summarizer checks the full
selection, counter reconciliation, shared-ID indexes, exact control result
and explicit output-field whitelists. The cohort completed with exit code 0;
all 131 result objects and both terminal logs are retained.

M5 available space was 6,597,884 KiB at the first read-only `df`, about 4.89 GB
at canary start and 5,046,759,424 bytes after the cohort. Final `df` reported
4,924,100 KiB available. These are observations of shared fleet storage;
changes are not attributed to this task. No cleanup or process control occurred.

## Reproduction and limits

Helpers are [inventory_bacdive_typed_materials_131.py](../scripts/adhoc/inventory_bacdive_typed_materials_131.py),
[the M5 launcher](../scripts/adhoc/run_bacdive_typed_inventory_m5.sh) and
[the aggregate verifier](../scripts/adhoc/summarize_bacdive_typed_inventory_131.py).
Outputs use exclusive creation and must be new paths. The existing receipts
and historical acetone PR1941 remain unchanged. The earlier canary-ordering
issue [#1942](https://github.com/CultureBotAI/MediaIngredientMech/issues/1942)
remains open against its pinned historical helper; this new inventory verifies
its canary before the cohort traversal.

Ruff and shell syntax checks passed. The native source parser and locator were
exercised by the actual persisted canary and cohort. The local aggregate
verification passed, including all 131 materials and both full-source counts.
This work adds no native scientific vote: apparent source agreement alone
does not establish all chemical identities or authorize 131 bindings.

Digests contain only aggregate ordered material-identity projections or sets
of hashes of material field values. Original records, item coordinates,
assay results, conditions, recipes, organism associations and other private
fields are not exported. A record's entire payload is transient only inside
the native streaming reader. The namespace-authority hold remains unresolved.

Primary receipt hashes:

- Selection: `3f84bbfe7d38f2570d26b85340e6bce0f5e78d6889b0ff73730983bbe50b1d9c`
- Canary: `756e0454a91d91d34568b25c5317687cd40913b41419bbb76122a902ddaf4c6c`
- Cohort: `bf515ff8ba64791723f6683b4eed5798682f29a21527d1a9f3bcd36690203c78`

## Separate PR review

[Draft PR 1946](https://github.com/CultureBotAI/MediaIngredientMech/pull/1946)
was reviewed read-only at `c24a6899bd75708476030a1a54552fb14b501d13`.
The actual GitHub diff contains the 11 new inventory, provenance and helper
files only. The review checked source pins, exact native imports, the canary
guard before cohort traversal, per-key versus union counting, the explicit
zero categories, shared-ID behavior, output field restrictions, and the
distinction between proposal membership and accepted bindings. No new finding
was identified. No files or outputs were changed during that pass.
