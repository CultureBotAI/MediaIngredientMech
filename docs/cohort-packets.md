# Preparatory cohort packets

The separate [review-input contracts](cohort-review-inputs.md) for substantive or unresolved current
owners are described in their own contract document. They do not change the
eligibility or approval gates of the original contracts below.

`mediaingredientmech.cohort_packet` is one parameterized runner for the
`culturemech-v3-selected/v1` and `kg-selected-owner-payload-v2` contracts.
Both use the same freshness, capture, publication and pairing engine. `prepare`
consumes already selected, independently audited input packets. The separate
`acquire` entry below produces a finite CM or KG selection for independent audit.
Neither entry calls a provider, changes records, invokes a native exporter or
grants approval.

The runner reconstructs every selected source component from the complete raw
recipe, checks the whole accepted case and occurrence payloads, preserves all
REMOVE/REPLACE and held payloads, and checks both owner byte versions. This
initial contract permits only permanent-ID, legacy-ID and appended-history
owner changes. A substantive owner change refuses; it requires a separately
reviewed contract, not an override. Full 18-string historical binding rows and
whole original decision objects remain distinct digest domains. Historical
SUPPORTED/WITHHOLD is retained literally and never transferred.
The selected occurrence's `original_row_sha256` and the source mention's hash
both cover the native inventory payload, before the intake adds attribution.
The complete augmented row remains in the packet, with its case/product/row
coordinates and presence/lane checks intact. Base and variant native hashes
exclude the appended presence flag; held native hashes include the original
`counts_as_presence` cell. These are not augmented-row digests.
The CM historical projection's `current_owner_selected` is strictly null,
alongside its unbound current-R/after/transition claims. This unknown-selection
value is distinct from the strictly false `science_approval` and
`source_approval` flags; the runner does not coerce one domain into the other.

The KG adapter consumes its audited full selected source objects, original
extraction result and read-input ledger. It preserves whole source-node and
occurrence cells, every provider case, decision, origin and owner candidate.
Multiple conflicting owners remain unselected and cannot become limited paired
preparation. KG observations have no invented CM positive/context lane counts.
Its historical domain is original provider decisions and origins; it never
manufactures CM 18-cell rows or a current-R inspection.

## Commands

Use the maintained Python 3.13 environment with this checkout on its import
path. Do not install into or repoint an active campaign environment.

```sh
PYTHONPATH=/absolute/isolated-checkout/src python3 -B -m mediaingredientmech.cohort_packet \
  prepare --cohort-manifest /absolute/cohort.json --sha256 MANIFEST_SHA256

PYTHONPATH=/absolute/isolated-checkout/src python3 -B -m mediaingredientmech.cohort_packet \
  pair --packet /absolute/packet/MANIFEST.json --packet-sha256 PACKET_SHA256 \
  --primary /absolute/primary.json --primary-sha256 PRIMARY_SHA256 \
  --skeptic /absolute/skeptic.json --skeptic-sha256 SKEPTIC_SHA256 \
  --output /absolute/new-paired-directory
```

The command and environment require independent review before real execution.
Output paths must be new directories under an existing parent and cannot
overlap an input or authoritative data/mappings directory. Existing output is
never resumed or overwritten. Partial outputs on failure are retained as
failed operation evidence and confer no acceptance.

## Cohort manifest

### Finite CM acquisition

The `acquire --cohort-manifest PATH --sha256 HASH` subcommand uses the same
runtime, Git, content references, held-source checks and publication engine.
Its explicit contract is `culturemech-v3-acquisition/v1`. The distinct KG
acquisition contract is described below; existing selected preparation is unchanged.

The additional closed `acquisition` object contains:

- `policy: historical-supported-single-owner-id-history-only/v1` and
  `lower_bound_exclusive`. Requested positions must be the exact ordered next
  eligible prefix of the pinned metadata, excluding every declared prior roster.
  This policy selects a historical stratum; it does not transfer its support.
- `exclusions: {root, rosters, acquired}`. `rosters` contains content references
  for every recursively named `ROSTER.json` below `current-cm-source-science*`.
  `acquired` contains `{manifest, roster}` references for every completed
  `MANIFEST.json` below `current-cohort-acquisition*`. Enumeration includes
  ignored and hidden files and is rechecked in the final metadata tail. Each
  acquired roster must match its content-addressed packet reference.
- `carriers: {occurrences, held_occurrences, recipes}`. These reference the
  original ordinary TSV, separate native held TSV (null only when no selected
  held rows exist), and original gzip tar archive. Each is hashed in full using
  the reviewed held Source, without retaining the full carrier in memory, then
  streamed from that same descriptor. Parsing retains complete selected rows or
  members. The two sequential reads are explicit; no performance gain is claimed.
- `historical_documents`, `historical_owners`: complete content-reference lists
  for the selected whole original decision documents and before-owner bytes.
  `current_owners` retains its existing complete after-owner meaning.
- `archive_prefix: producer/`. Selected members must be unique regular files
  with exact producer-manifest hashes and byte lengths. No archive member is
  extracted into the filesystem.

Acquisition `inputs` has thirteen exact roles: `readiness`, `delta_index`,
`pair_index`, `coverage`, `case_packet`, `recipe_manifest`, `owner_deltas`,
`routes`, `binding_package`, `binding_manifest`, `dispositions`, `supported`,
`withheld`. These are existing captured sources, never regenerated producers.
`authority` is three empty lists. `expected` contains only `cases`, `bindings`,
`supported`, `withheld`: the case count and complete historical partition counts.
Occurrence/lane counts come from the pinned roster metadata and native cases;
remaining counts are observed and conserved by the unchanged selected adapter.
The partition check preserves all 18 string columns, original ordinals and
native canonical hashes before selecting any rows.

Acquisition outputs occupy a fresh child of an existing private
`root/current-cohort-acquisition*` parent, so later acquisition manifests must
account for them. They contain the eight selected CM roles, whole conservation
accounts, original manifest/provenance, and an `acquisition_scope` object that
explicitly requires independent actual audit and subsequent authority context.
These are not native source inputs or approved scientific reports. `prepare`
still requires a separate exact selected-payload manifest, including actual
audit provenance and captured authority selections; it does not silently reuse
an acquisition manifest. Do not pair acquisition output as scientific review.

### Finite KG acquisition

The same `acquire` command accepts `kg-source-acquisition/v1`. Its closed
`acquisition` object has `policy: explicit-whole-kg-source-selection/v1`,
`exclusions`, `carriers`, `historical_documents`, `historical_owners`, and
`occurrence_table`. There is no chemical-name matcher or historical-support
filter. The reviewed manifest selects exact, ordered, previously unreserved KG
source positions; the complete readiness rows are retained.

`exclusions` uses the same root/rosters/acquired shape. KG legacy rosters are
the direct `ROSTER.json` leaves in each `current-kg*` directory, including
gitignored files. Nested synthetic diagnostic fixtures are outside this
assignment namespace. A newly added or unlisted direct roster still refuses.
All parameterized acquisitions share the existing
`current-cohort-acquisition*` reservation namespace. Repeated source positions
refuse rather than duplicate an accepted review assignment.

The eight input roles are `readiness`, `owner_deltas`, `provider_cases`,
`context`, `origins`, `position_map`, `source_manifest` and `review_coverage`.
The last is the complete captured prior-review coverage document. Each case's
family, position and source ID must match readiness; all its KG cases are
excluded even when their review lives in a cross-family packet without a KG
roster. This is duplicate-assignment protection, not approval of earlier
science or a completeness claim for the final release. The two held
`carriers` are the complete combined `nodes` TSV and the original KG
`occurrences` TSV. `occurrence_table` is the exact original table key in the
native position map. Both carriers are authenticated in full and then streamed
from their held descriptors. The source manifest pins the node, provider and
position-map inputs. Every original occurrence has one original/combined join;
duplicate, missing, foreign or differently pinned joins refuse.

Each selected source remains one whole identity across all its providers.
The original node's case/provider inventories, full provider objects, complete
historical decisions and readiness references must agree. Historical owner
candidates must match the original provider owner lists, their exact pointer
lineage and both byte versions in the delta index. Every candidate link remains,
including repeated references to one pair. Zero or multiple distinct pairs
leave the singular owner projection null. No current owner is selected.
The existing owner-change contract remains limited to permanent-ID,
legacy-ID and appended-history changes. A selected substantive owner change
refuses the packet; it is not silently omitted or admitted under this extension.

Original proposal documents are selected through the declared operation and
proposal binding, checked against their original bytes and captured context.
For a deferred origin without an operation, the runner instead checks the native
original-universe rule: a declared `wNN-proposals` or `wNN-gyps-proposals` binding
and exact proposal ID must identify exactly one full origin. Its proposal role,
published head and worker intake head must agree, its original accounting and
evidence hashes must match the retained context, and no legacy operation may
claim it. Only the authentic deferred shape (absent accounting operation key,
explicit null obligation operation) is accepted by this path. The complete
accounting, proposal, binding and obligation are retained with null operation
and owner selection and false approval gates. Deferral is never acceptance.
A worker prefix alone is attribution, never a guessed document route. The
manifest must bind exactly the required original proposal documents and
historical/current owner files; extra or missing selected content refuses.

`expected` contains the same seven KG conservation counts as selected
preparation. Output retains `roster`, `selected`, `result`, and
`extraction_inputs` in the existing owner-payload-v2 shape, plus conservation,
the original manifest, provenance and acquisition-scope objects. The result's
selected/input references resolve to the exact content-addressed output bytes.
Independent actual-output audit is required before a separately reviewed
`kg-selected-owner-payload-v2` preparation manifest supplies authority context.
Neither extraction nor preparation grants native R, source or scientific
approval, changes occurrence units, or introduces CM lane semantics.

### Selected preparation

The closed top-level fields are:

- `schema: mim-preparatory-cohort/v2`, `contract`, `cohort_id`;
- exact ordered `positions` and `expected` conservation counts;
- `inputs`: references for `roster`, `cases`, `occurrences`, `recipes`,
  `owners`, `decisions`, `routes`, `historical_bindings`;
- `authority`: explicit captured declaration IDs, complete other documents and
  finite CSV column/regex selections. These are capture selections, not
  chemical normalization or evidence endorsement;
- `provenance`: exact actual execution/audit receipts to retain as bytes;
- `current_owners`: the complete current owner paths and content references;
- `code`: every loaded MediaIngredientMech implementation file;
- `freshness`: the reviewed writer, exact Git/index/status/installed context,
  physical runtime and literal symlink chain, dependency versions, and inherited
  metadata references;
- `output`: the new absolute packet directory;
- `output_parent`: the existing private parent path, exact physical identity
  and complete ancestor identities, using the reviewed writer's binding shape.

A content reference is exactly `{path, sha256, bytes}`. The root manifest's
digest comes from the reviewed command, not from a mutable adjacent default.
The manifest is retained byte-for-byte in the packet.

For KG, the input roles are instead `roster`, `selected`, `result` and
`extraction_inputs`, matching the existing audited owner-payload version 2
contract. Expected counts are cases, occurrences, provider_cases,
historical_decisions, origin_proposals, owner_pairs and owner_candidate_links.
All original candidate links remain, even when several refer to the same pair.

The private writer is supplied as a content reference and must match the
already-reviewed SHA256
`2a7233a6144e4d0eb1df1fdd35d21139b51e8bae78cc5caaf238728b113efdf9`.
The runner reuses its held-source and output interfaces; it adds no inode
wrapper hierarchy. Full reads are declared in the manifest. Other inherited
large-source/cache references receive metadata checks only. They are never
passed to the writer as sources to rehash. Updating the writer requires separate
code review.
The smaller Git index, installed application/maps/beforeimages and physical
runtime also receive full content checks during freshness checks.

Only the exact recorded clean state or exact installed-candidate state is
supported. The latter is limited to the two named modified canonical mapping
files, all four installed output hashes, completed application and original
beforeimages. It does not waive HEAD/index changes, an extra dirty path or a
missing beforeimage, and does not claim the native verifier succeeded.
All Git subprocesses have a 30-second timeout. Runtime links are checked again
after reading the physical executable. Metadata bindings are not automatically
refreshed on refusal.

## Outputs and acceptance

Objects use their SHA256 as a `.blob` filename. `MANIFEST.json` pins every
role/object and the separate `COMMAND.json`. Input raw recipes, owner pairs,
original decisions and full historical rows stay byte-exact. Derived contexts
and selected captured authorities have their own objects. Provenance is
retained as evidence, not interpreted as a new scientific vote.

After all external Git/runtime calls, the runner checks the final output
membership and exact bytes. After the last long read it checks every held
input, runtime link and output's full metadata state, plus parent identities
and membership. It then only closes descriptors; no further read or external
command follows. The parent is held before the first guard and child creation
uses its directory descriptor. This covers the retained late-binding/command
and parent replacement findings. A zero exit requires those checks.
Independent actual-output conservation/readback is still a
separate prerequisite before scientists use a real packet.

Derived conservation, authority and comparison objects use the explicit
private domain `mim-preparatory-unicode-escape-json/v1`. Every JSON string key
and value is reversibly encoded with Python's `unicode_escape` before JSON
serialization; `read_private_json` decodes and checks canonical roundtrip.
This preserves individual surrogate code points, literal backslash escapes
and the distinction between an adjacent surrogate pair and a non-BMP scalar.
The packet manifest names the encoding for each derived object. Original input and review blobs stay
byte-exact. KG whole selected-payload digests name this private domain;
native source-node, CM case and historical binding digests remain unchanged.

Every packet and pairing keeps `scientific_approval`, `source_approval` and
`native_operation` false; native R, after-payload and transition-entry hashes
remain null. Qualifying a native R, replay/conservation, source transition,
scientific RecordReview reports and release verification belong to their
supported native workflows. Ordinary map bytes are context, never inherited
scientific support.

## Independently frozen decisions

The pair command accepts two already saved, separately hash-pinned documents
with this closed structure:

```json
{
  "schema": "mim-cohort-decisions/v2",
  "packet_sha256": "sha256 of the original packet MANIFEST.json",
  "reviewer": "distinct reviewer identity",
  "role": "primary",
  "opposing_reasons_read_before_freeze": false,
  "decisions": [{
    "case_id": "exact case ID",
    "case_sha256": "complete case payload digest in the declared domain",
    "case_digest_domain": "exact domain copied from this packet's case account",
    "owner_sha256": "exact current owner digest",
    "disposition": "WITHHOLD",
    "scope": "precise whole-source/form scope assessed",
    "reason": "full independent rationale",
    "limits": ["explicit unresolved scope or scientific limit"],
    "evidence": ["captured source locator"]
  }]
}
```

The other role is `skeptic`. Preparation dispositions are
`LIMITED_PREPARATION`, `WITHHOLD` and `CONTEXT_ONLY`. All cases must be covered;
context/held lanes cannot be promoted to positive preparation. A differing
disposition or exact scope conservatively withholds the whole case. Both
complete original documents are preserved. The independence field is a
reviewer attestation, not machine proof of cognition; genuine freeze receipts
and comparison order must also be retained by the coordinator. Pairing does
not create native scientific reports or edit either original.

Pairing rechecks inherited input state without rescanning the already captured
large authority inputs. It rereads the packet and frozen review bytes against
their exact content hashes, then holds their metadata through the final tail.
The pair output uses the same bound existing parent as the packet.

## Validation and rollout

Run the focused tests with the checkout's import path:

```sh
PYTHONPATH=src python3 -m pytest tests/test_cohort_packet.py tests/test_cohort_acquisition.py tests/test_kg_cohort_acquisition.py -q --no-cov
```

The optional `MIM_PACKET_TEST_WRITER` variable enables synthetic integration
against the exact reviewed writer. It does not point to any campaign input.
The integration test mocks external Git/runtime calls; dedicated controls
exercise their refusal branches.

Each new acquisition contract requires an independently reviewed code revision,
exact manifest, one actual bounded canary and independent output audit before
larger cohorts. Retain genuine command/terminal receipts and all failed partial
outputs. Synthetic tests do not establish real-campaign acceptance or speedup.

