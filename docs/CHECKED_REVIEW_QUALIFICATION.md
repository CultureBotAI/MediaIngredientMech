# Qualification of the historical review cache

This is an offline M1 experiment for MediaIngredientMech #1940 and #1999. It does not register a writer, grant approval, change the historical producer, apply records or publish a release. Keep the active M5 process on its original code. No production path selects this cache.

## What the experiment checks

The reference is the completed historical adoption, pinned by its manifest and application receipt. The recorded order contains 584 decisions with two reviews each. There are 421 decisions to create a distinct concept, eight bindings to existing concepts and 155 identity holds. Neither a cache hit nor a successful comparison resolves a hold.

The experiment combines two changes (#2127). It loads one fresh parser module per pass, which lets the module reuse its LinkML schema validator. It also reuses successful parses of schema-validated YAML with matching regenerated Markdown. It keeps at most eight entries for one admission pass. A key includes the canonical review path and SHA-256 digests of the YAML, Markdown, schema and parser. Each lookup checks the bytes against the pins and checks the underlying frozen files. A miss checks again after parsing. Failure discards the pass. There is no serialized cache. The reduction in parse calls measures the document cache. The timing and memory figures measure both changes together. Isolating the time saved by document reuse alone would require a control with the shared parser and document reuse disabled.

This qualification relates to #1347. The experimental adapter is separate from the implementation proposed in #1349. It leaves the captured adoption source intact.

The qualification adapter uses the captured functions' original code and defaults with private global dictionaries for the parser dependency and progress callback. Before use and after validation, it checks the live functions and defaults against separately compiled, pinned source (#2132). It never edits the producer's module bindings. Each reference still runs Git provenance, evidence and per-target checks. The retained reviews attest to working-tree inputs. The provenance checks preserve that distinction and do not independently establish that the reviewed bytes were committed. The original admission checks dispositions, source ownership, reviewer independence and holds. The harness independently checks the entire original input inventory before and after admission. A changed producer, unsupported schema or different parser fails closed.

## Reproduction with retained M1 evidence

Use the audited Python 3.13 environment. Set `MIM_BENCH` to the historical manifest, request and payload directory. Its parent holds the predecessor fit context. Set `MIM_CACHE_RUN` to the private evidence directory with the original application receipt and a matching local Git checkout under `root`. For the backup experiment, set `MIM_V7_PREFLIGHT_REQUEST` to the pinned source correction request and `MIM_V7_SOURCE` to the separate local v7 inventory checkout. Run from the MIM worktree with the package source and repository on `PYTHONPATH`. Use a new alphanumeric label for every attempt.

The historical checkout must contain the required Git objects and original file bytes. The input helper uses original beforeimages for changed owners. On case-insensitive filesystems it gives the two PPLO spellings distinct physical storage while retaining both logical keys. The retained checkout depends on its local Git object store. Preserve it while the comparison is running.

1. Verify the reconstructed inputs with `python -B -s scripts/adhoc/mim_history_inputs.py verify all`. The expected count is 7,346.
2. Run `bash scripts/adhoc/mim_cache_serial.sh "$PYTHON" pilot LABEL`, where `PYTHON` is an absolute interpreter path. Check the successful exit marker, the nonempty original and cached records, and their byte equality. This pilot has two misses and cannot demonstrate reuse.
3. Run the same command with `all` replacing `pilot`. It checks free space before each run and executes the cached and uncached validators serially in separate interpreters. Each must reproduce the full historical sequence. The launcher compares the pilot and current code, interpreter, environment and runtime fingerprints before each arm (#2130). Repeat the pilot if anything changes. The runner checks every payload hash, both review references, all four review file hashes, disposition, identity and other holds. It independently requires 1,168 provenance checks, 351 parses, 817 hits and a high-water count of eight entries for this generation.
4. After the successful exit marker, run `python -B -s scripts/adhoc/mim_review_timing.py LABEL` to verify the final comparison and print results. The comparison links each arm's raw log, progress, completion and cache statistics to the final record. The timing report rechecks those links, verifies stage counts and checks elapsed counters against each run's duration (#2131). These hashes detect mismatches in local evidence. They are not an external signature. A progress line, pilot, or one completed side is insufficient. Reject a missing receipt, changed implementation, different runtime between runs or any unequal record bytes.

The original historical receipt used CPython 3.13.2. Both comparison arms use the same local CPython 3.13.12 with the recorded package versions. This comparison covers the historical admission decisions. It cannot establish final graph or release reproducibility.

## Offline backup proof

Run `"$PYTHON" -B -s scripts/adhoc/mim_backup_probe.py PHASE LABEL` from the checkout containing this code. Start with `plan`, then use `pilot`. Verify the single backup, byte count and hash before running `all` with the same label. The public code uses the native reservation and frozen-file checks from this checkout and the pinned inventory from a separate local source. The registered writer is not required (#2134).

The proof covers 9,990 expected path states, including three absent targets. It temporarily raises a low soft descriptor limit to at least 16,384 for this process. It preserves higher settings and restores the previous limit on exit. All 9,987 backups and the receipt stay open simultaneously during reservation. The probe checks identities, bytes, source files and absences before finalizing the receipt and after close (#2128). The private probe directory is checked before journal and summary writes. The last step rechecks the closed files and publishes a separate `verified.json` for this probe.

After writing the first copy the proof requires room on the same volume for a second set, the candidate, receipts and the 15 GiB M1 floor (#2133). Each copy uses at least the greater of physical and block-rounded logical allocation for every file. The candidate allowance covers one such set or the supplied larger estimate. Metadata gets another 16 MiB. This is a preflight estimate. It cannot reserve space against concurrent writers.

The stage journal records stage entry, return or failure, elapsed wall time, process CPU time and process high-water RSS in bytes. Nested timings overlap. CPU and RSS exclude subprocesses. Optional local monitoring hooks require Python 3.12 or later. Native timings and operational policy remain authoritative for leases.

## Interpreting the offline checks

Cache entries hold private copies. Each hit returns a separate document. A failed parse or input recheck leaves the existing eight entries intact until the pass exits. Monitoring counts a failed inner stage even if the outer stage catches the exception and returns normally. The runner keeps the original timestamp precision until it calculates stage durations.

The serial launcher checks both the working volume and the evidence volume before creating the run log. If the check fails, the log and exit marker can both be absent. Use a fresh label for the next pilot and full comparison.

The reservation receipt is provisional. A failed write invalidates the open receipt, and a later failure can leave a receipt marked `reservation_only`. Keep it for diagnosis. Only `verified.json` with `verified` set to true records successful completion of an offline proof. The probe retains the original source and backup identities, absences, journal and receipt through that final check. The resulting evidence describes that point in time. Any later operation needs fresh checks.

## Before enabling production

The offline preflight stops after evidence verification. It cannot produce an applicable candidate (#2129). Any future writer must keep the native stage ineligible for use until its own bound completion checks pass, including final input verification, limit restoration and durable reporting. A sibling report alone cannot enforce this because a native consumer can read a manifest independently.

Require a complete comparison, independent technical review of the exact implementation, a versioned capture that binds all new code, and approval of the actual writer change. Preserve the original historical verifier. A later production qualification must also test failures, original-root identity, resource limits and the complete preparation. No result in this experiment authorizes a new M5 run or an application.
