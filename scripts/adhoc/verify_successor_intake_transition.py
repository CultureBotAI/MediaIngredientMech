"""Numerically and natively verify the December intake expansion; MIM #1734, 2026-12-09.

Supply the exact candidate checkout, the recorded historical endpoint root, the
original early-cohort readbacks, and an exclusive output location. Inspection
writes an evidence receipt. --require-generation refuses if a native endpoint
is missing. --canary selects the single final source-changing commit.
"""

import argparse
import json
import os
import sys
from pathlib import Path

import audit_successor_owner_intake_continuity as audit

TOOL_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOL_ROOT / "src"))
sys.path.insert(0, str(TOOL_ROOT / "scripts"))

import record_review as reviews  # noqa: E402

from mediaingredientmech.curate import stable_sssom_publication as publication  # noqa: E402
from mediaingredientmech.curate.publication_guard import FrozenFile, no_alias  # noqa: E402
from mediaingredientmech.validation import intake_source_transition as native  # noqa: E402
from mediaingredientmech.validation import semantic_owner_transition as owners  # noqa: E402

AUDIT = "reports/successor_owner_intake_continuity_20261209/intake-steps.json"
AUDIT_SHA = "2da46d46459ab6c174af92a39a7051b7e45c2cb353d34e19263aa8eddf975c0d"
CLAIMS = ".temp/seven-cas-dispositions-claims-full-v1/CLAIMS.json"
CLAIMS_SHA = "884b06f20405cf53093d186f0be7abc16268b7696231077e3f83ab62fc380de2"
REVIEW = "reviews/structured/20261209T050419Z-cyclopentanol-catalog-component/review.yaml"
REVIEW_SHA = "c0e366765e50a82c4aa193a4d13ef6aea98bfe97e76d950e23e30dd032b8edc4"
REVIEW_MD_SHA = "010bfcd3bc04c17d31d1a8e20b89980cc97ceea11cb019c7deba3887f9542591"
BLOCKER = "MIM:0000794 has a current field review, but its historical source application has no indexed owner postimage. Stable generation requires a completed native intake-expansion endpoint binding the whole acquisition, the recorded owner changes and their scientific/operational authority."


def pinned(root, name, digest):
    raw = FrozenFile.capture(root / name).content
    native.require(native.sha(raw) == digest, "evidence hash mismatch: " + name)
    return raw


def metadata(root, rev, paths):
    found = {}
    raw = audit.git(root, "ls-tree", "-rz", "--full-tree", rev, "--", *paths)
    for item in raw.split(b"\0")[:-1]:
        spec, name = item.split(b"\t", 1)
        mode, kind, oid = spec.split()
        native.require(mode == b"100644" and kind == b"blob", "nonregular source product")
        found[name.decode()] = oid.decode()
    return found


def original_cas(archive, candidate):
    ep_ref = {"path": audit.ENDPOINT, "sha256": audit.EP_SHA}
    endpoint = json.loads(pinned(archive, audit.ENDPOINT, audit.EP_SHA))
    manifest = audit.verified(archive, endpoint["manifest"])
    receipt = audit.verified(archive, endpoint["receipt"])
    request = audit.verified(archive, manifest["request"])
    claims = json.loads(pinned(archive, CLAIMS, CLAIMS_SHA))
    native.require(claims["head"] == audit.BASE, "CAS evidence acquisition changed")
    native.verify_cas_withdrawals(
        claims,
        ep_ref,
        manifest,
        request,
        receipt,
        lambda p: FrozenFile.capture(archive / p).content,
    )
    try:
        publication.successor_native().Endpoint(candidate, endpoint)
    except ValueError as exc:
        reason = str(exc)
        if reason != "Curation successor: invalid/foreign successor endpoint":
            raise
    else:
        raise ValueError("historical root unexpectedly admitted as the current source")
    return {e["owner"]["path"]: e["owner"]["sha256"] for e in claims["entries"]}, reason


def scope_review(root, step):
    (gap,) = step["owners_without_indexed_postimage"]
    pinned(root, REVIEW, REVIEW_SHA)
    pinned(root, str(Path(REVIEW).with_name("review.md")), REVIEW_MD_SHA)
    report = reviews.read_review(root, REVIEW, root / "schema/record_review.yaml")
    native.require(
        reviews.source_provenance(root, report)["status"] == "git_commit_verified",
        "unverified scoped Git review",
    )
    return native.validate_current_scope_review(report, REVIEW_SHA, gap, audit.FINAL)


def protected_publication(root, blob, revisions):
    """Include mapping-only commits too, preserving all four paths and explicit absence."""
    pins_by_oid = {}
    states = []
    prior = None
    for rev in revisions:
        entries = metadata(root, rev, publication.OUTPUTS)
        state = {}
        for name in publication.OUTPUTS:
            oid = entries.get(name)
            if oid is not None and oid not in pins_by_oid:
                pins_by_oid[oid] = native.sha(blob(rev, name))
            state[name] = pins_by_oid.get(oid)
        if state != prior:
            states.append({"revision": rev, "sha256_by_path": state})
            prior = state
    return states


def live_snapshot(root, expected_owners, other):
    frozen = publication.native().inventory(root)
    native.require(
        publication.native().hashes(frozen) == expected_owners,
        "live owner corpus differs from the complete acquisition",
    )
    absent = []
    maintained = []
    for name, pin in other.items():
        if pin is None:
            native.require(
                not os.path.lexists(root / name), "unexpected live source product " + name
            )
            absent.append(root / name)
        else:
            file = FrozenFile.capture(root / name)
            native.require(native.sha(file.content) == pin, "live source product differs: " + name)
            maintained.append(file)
    return frozen, maintained, absent


def verify(root, archive, readbacks, canary):
    native.require(
        audit.git(root, "rev-parse", "HEAD").decode().strip() == audit.FINAL,
        "live acquisition must have the exact candidate HEAD",
    )
    evidence = json.loads(pinned(TOOL_ROOT, AUDIT, AUDIT_SHA))
    rows = evidence["steps"]
    (gap_step,) = [s for s in rows if s["owners_without_indexed_postimage"]]
    corroboration = scope_review(root, gap_step)
    full_revs = (
        audit.git(root, "rev-list", "--first-parent", "--reverse", audit.BASE + ".." + audit.FINAL)
        .decode()
        .splitlines()
    )
    changes = (
        audit.git(
            root,
            "rev-list",
            "--first-parent",
            "--reverse",
            audit.BASE + ".." + audit.FINAL,
            "--",
            *audit.SCOPE,
        )
        .decode()
        .splitlines()
    )
    native.require(changes == [r["revision"] for r in rows], "source step sequence differs")
    rows = rows[-1:] if canary else rows
    source_start = rows[0]["first_parent"] if canary else audit.BASE
    excluded = (
        publication.native()._CAPTURE.script("scripts/aggregate_records.py").PER_RECORD_ONLY_FIELDS
    )
    with audit.reader(root) as blob:
        protected, ep = audit.endpoint_proof(root, archive, blob)
        cas_owners, native_refusal = original_cas(archive, root)
        native.require(
            ep == evidence["predecessor"]
            and cas_owners == protected == evidence["protected_owner_postimages"],
            "original source or CAS protected inventory differs",
        )
        owner_receipts, ledger_receipts, refs = audit.receipt_inventory(root, readbacks, blob)
        native.require(refs == evidence["evidence_file_sha256"], "receipt inputs changed")
        raws = owners._git_baseline_owners(root, source_start)
        pins = {p: native.sha(raw) for p, raw in raws.items()}
        records = {p: native.load_record(raw) for p, raw in raws.items()}
        del raws
        oids = metadata(root, source_start, ["data/ingredients"])
        previous_aggregates = {}
        collections = {}
        steps = []
        for original in rows:
            rev = original["revision"]
            reproduced = audit.check_step(
                root, rev, blob, owner_receipts, ledger_receipts, protected
            )
            native.require(reproduced == original, "verified input receipt differs at " + rev)
            current = metadata(root, rev, ["data/ingredients"])
            delta = {p for p in current if current[p] != oids.get(p)}
            native.require(
                set(oids) <= set(current)
                and len(delta) == original["owners_added"] + original["owners_modified"],
                "Git membership or unchanged complement differs at " + rev,
            )
            for path in delta:
                raw = blob(rev, path)
                pins[path] = native.sha(raw)
                records[path] = native.load_record(raw)
            native.require(
                all(pins[p] == pin for p, pin in protected.items()),
                "a protected CAS afterimage changed",
            )
            aggs = metadata(root, rev, audit.AGGREGATES)
            native.require(set(aggs) == set(audit.AGGREGATES), "incomplete aggregate pair")
            for name, category in zip(audit.AGGREGATES, ("mapped", "unmapped"), strict=True):
                if previous_aggregates.get(name) != aggs[name]:
                    collections[category] = native.load_record(blob(rev, name))
            native.validate_registry_and_aggregates(
                records,
                blob(rev, audit.REGISTRY),
                blob(rev, audit.LIFECYCLE),
                collections,
                excluded,
            )
            steps.append(
                {
                    "revision": rev,
                    "owners": len(pins),
                    "owner_inventory_sha256": native.inventory_digest(pins),
                    "registry_sha256": original["registry_after_sha256"],
                    "changed_owner_postimages": len(delta),
                    "receipt_pinned_postimages": original["owners_with_receipt_postimage"],
                    "historical_gaps": original["owners_without_indexed_postimage"],
                }
            )
            previous_aggregates = aggs
            oids = current
        native.require(
            oids == metadata(root, audit.FINAL, ["data/ingredients"])
            and len(pins) == evidence["candidate_native_owner_paths"],
            "last source step differs from acquisition",
        )
        revisions = [
            source_start,
            *(full_revs[full_revs.index(rows[0]["revision"]) :] if canary else full_revs),
        ]
        publication_history = protected_publication(root, blob, revisions)
        other = {
            p: native.sha(blob(audit.FINAL, p))
            for p in [*audit.AGGREGATES, audit.REGISTRY, audit.LIFECYCLE, audit.MARKER]
        }
        other.update(publication_history[-1]["sha256_by_path"])
        files, maintained, absent = live_snapshot(root, pins, other)
        native.require(
            all(f.content == blob(audit.FINAL, p) for p, f in files.items()),
            "live owner differs from immutable acquisition",
        )
        for f in (*files.values(), *maintained):
            f.verify()
        native.require(
            set(publication.native().inventory(root)) == set(pins),
            "live owner membership changed during verification",
        )
        native.require(
            audit.git(root, "rev-parse", "HEAD").decode().strip() == audit.FINAL,
            "acquisition HEAD changed during verification",
        )
        native.require(
            not any(os.path.lexists(p) for p in absent),
            "source product appeared during verification",
        )
    return {
        "schema_version": 1,
        "capability": "december-intake-source-evidence-verification-v1",
        "verification_scope": "last_intake_canary" if canary else "complete_intake_lineage",
        "candidate": audit.FINAL,
        "predecessor": audit.BASE,
        "predecessor_endpoint_sha256": audit.EP_SHA,
        "historical_cas_claims_sha256": CLAIMS_SHA,
        "reviewed_audit_sha256": AUDIT_SHA,
        "verified_current_scope": corroboration,
        "protected_cas_owner_sha256": protected,
        "receipt_coverage": audit.receipt_coverage(rows, not canary),
        "source_steps": steps,
        "publication_snapshots": publication_history,
        "live_source_sha256": other,
        "complete_live_owner_inventory_sha256": native.inventory_digest(pins),
        "complete_live_owners": len(pins),
        "production_endpoint": None,
        "native_rejection_of_archived_endpoint_at_candidate": native_refusal,
        "generation_ready": False,
        "blocker": BLOCKER,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("root", "archive", "native-readbacks", "output"):
        parser.add_argument("--" + arg, required=True, type=Path)
    parser.add_argument("--canary", action="store_true")
    parser.add_argument("--require-generation", action="store_true")
    args = parser.parse_args()
    result = verify(
        args.root.resolve(), args.archive.resolve(), args.native_readbacks.resolve(), args.canary
    )
    raw = (json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    parent = args.output.parent
    parent.mkdir(parents=True, exist_ok=True)
    no_alias(parent)
    if not args.output.exists():
        with args.output.open("xb") as fp:
            fp.write(raw)
    native.require(
        FrozenFile.capture(args.output).content == raw, "immutable evidence receipt differs"
    )
    print(
        json.dumps(
            {
                "receipt_sha256": native.sha(raw),
                "complete_live_owners": result["complete_live_owners"],
                "receipt_coverage": result["receipt_coverage"],
            },
            sort_keys=True,
        )
    )
    if args.require_generation:
        print(BLOCKER, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
