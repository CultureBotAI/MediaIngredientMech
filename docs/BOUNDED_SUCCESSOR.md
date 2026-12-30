# Bounded historical review replay

Issue #2150 covers a separate producer for a direct adoption predecessor.
This producer is under qualification. The ordinary curation command does
not select it. Keep existing stages with the revision and runtime that
created them.

## Scope

The independent [comparison](CHECKED_REVIEW_QUALIFICATION.md) checks the
historical decisions. A production preparation must also reproduce the
original endpoint from the original repository, its beforeimages and the
complete captured implementation. The historical producer and the new
successor producer have different jobs. The adoption implementation owns
all scientific and administrative checks. The successor records the
additional code responsible for reusing parsed review documents.

The loader in `bounded_successor_producer.py` compiles the successor,
preparation module, checked reader, resource checks and measurement code
from its private capture. Use the returned implementation for the entire
transaction. The normal successor rejects a manifest from the bounded
implementation. Its source bytes remain pinned by the ordinary publisher.
There is no publication reader for this new capture yet (#2157).
A qualified installation must pin the entire new capture,
including the loader itself. There is no environment switch.

The adapter executes the original verification and preparation functions
in private namespaces. Only the admission call uses the checked reader.
Each admission starts a new parser, schema validator and empty cache. Both
scientific reviews and both provenance checks run for every decision,
including identity holds. Unknown admission, schema or parser bytes stop
the run. No cached value survives the admission pass. Each pass verifies
the current files again before returning.

## Preparation and readback

Run serially in a dedicated Python 3.13 process. Preparation probes file
limits, free space and simultaneous backup reservation on the actual
target volume before historical replay. Keep at least 15 GiB free beyond
the estimated backups and staged files. Preflight material is private to
the new stage. Keep that directory protected like other beforeimages.
The native profile still measures and reopens its separate backup set.

The preparation report under `operational_budget.measurement.checked_preparation` contains backup counts,
an inventory digest, the effective file limit, review statistics and
timings. Stage times overlap. Peak RSS is the high-water mark of the
process. The native manifest is the last output. Limit restoration,
input checks, backup verification and reporting precede its installation.
The manifest and budget hashes enter the existing technical acceptance.
The measurements describe one run and cannot confer approval. The bounded
reader also verifies the reservation receipt and each backup before use.
Enabled application checks capacity again before replay. It keeps the larger
limit through both native reservations and checks each recovery copy against
its original bytes before the first maintained write.

## Qualification on M1

1. Use the Python environment and private historical inputs from #2135.
   The reference is the retained uncached record file from that comparison.
2. Run the single full native fixture in
   `tests/test_bounded_successor.py::test_checked_prepare_apply_and_reopen`.
   The fixture works in synthetic repositories. Inspect the prepared report,
   original owner checks, application receipt and reopened endpoint.
3. With the checkout and its `src` directory on `PYTHONPATH`, run
   `python -B -s scripts/adhoc/qualify_bounded_successor.py pilot EVIDENCE`.
   Use a fresh directory. Check the saved record, two parses and two
   provenance checks. Repeat with `all` and the same directory. A changed
   implementation, environment or Git context requires a new pilot.
4. Verify the entire historical decision sequence and all input hashes.
   This exercise uses a reconstructed inventory and cannot establish
   identity of an original production root. The full fixture separately
   checks real admission, preparation, application and readback.

## Activation boundary

The December four-owner path reopens historical successors and publication
receipts. Its versioned qualification loader and checks differ from a direct
adoption predecessor. Do not replace a historical implementation, skip its
replay or transfer the direct fixture's result to that path. Before deployment,
require an independent technical review of the exact implementation, a complete
run against the intended source hierarchy and runtime, matching scientific
outputs, verified backups and a fresh fit within the operating lease. Keep
existing review holds and explicit approval boundaries.
