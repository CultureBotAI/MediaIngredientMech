"""Assemble the MIM candidate's complete mapping decisions for issue 1697 (2026-12-08).

Inputs are the pinned candidate, December release dispositions, policy assessment
and separate row reviews of changed and newly appended assertions. Produces the
ordinary native mapping review and position-indexed proofs. --canary writes a
single row proof and never writes a partial mapping-review.json.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from mediaingredientmech.export import reviewed_sssom as native

BASE = "865c13d8e6be03144d555babcc4e916ba98eef68"
CANDIDATE = "1aadd0e69040c2a331b8e1e6c009fcdd921b36c0"
REPORT = "reports/successor_sssom_20261208"
SOURCE = "mappings/ingredient_mappings.sssom.tsv"
REGISTRY = "data/ids/mim_id_registry.tsv"
LIFECYCLE = "data/ids/mim_id_lifecycle.tsv"
OFFICIAL = "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t", strict=True))


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return sha(raw)


def indexed(rows, key):
    result = {r[key]: r for r in rows}
    check(len(result) == len(rows), f"Duplicate {key}")
    return result


def body(raw):
    return b"".join(line for line in raw.splitlines(keepends=True) if not line.startswith(b"#"))


def check_scope(root, corrected):
    git(
        root,
        "diff",
        "--exit-code",
        CANDIDATE,
        "--",
        "data/ingredients",
        REGISTRY,
        LIFECYCLE,
        "MAPPING_SEMANTICS.md",
    )
    old = git(root, "show", f"{BASE}:{SOURCE}")
    current = (root / SOURCE).read_bytes()
    meta, fields, rows = native.read_sssom(root / SOURCE, content=current)
    previous_meta, old_fields, previous = native.read_sssom(root / SOURCE, content=old)
    check(len(previous) == 3014 and len(rows) == 9620, "Unexpected canonical population")
    check(
        body(current).startswith(body(old)) and rows[: len(previous)] == previous,
        "December rows or literal assertion bytes changed",
    )
    check(old_fields == fields, "Canonical field definitions changed")
    delta = {k for k in set(meta) | set(previous_meta) if meta.get(k) != previous_meta.get(k)}
    check(
        delta == {"mapping_date", "mapping_set_version"}
        and all(r["mapping_date"] for r in previous),
        "Unreviewed change in effective canonical metadata",
    )
    candidate_raw = git(root, "show", f"{CANDIDATE}:{SOURCE}")
    orig_meta, orig_fields, original = native.read_sssom(root / SOURCE, content=candidate_raw)
    if corrected:
        check(
            meta == orig_meta and fields == orig_fields and len(rows) == len(original),
            "Correction altered the canonical metadata, columns or population",
        )
        for position, (before, after) in enumerate(zip(original, rows, strict=True), 1):
            changed = {k for k in fields if before[k] != after[k]}
            allowed = {"mapping_justification", "confidence"} if position > len(previous) else set()
            if (
                position == 3088
                and before["subject_id"] == "MIM:0003443"
                and before["object_id"] == "CHEBI:27407"
            ):
                allowed.update({"source", "comment", "validation_method"})
            check(
                changed <= allowed,
                f"Unreviewed change to assertion fields at {position}: {changed}",
            )
    else:
        check(
            current == candidate_raw,
            "The original-candidate review requires its exact canonical bytes",
        )
    return current, rows, previous, original


def owner_inventory(root):
    owners = {}
    for path in sorted((root / "data/ingredients").glob("*/*.yaml")):
        raw = path.read_bytes()
        record = yaml.load(raw, Loader=yaml.CSafeLoader)
        accession = record["mim_id"]
        check(accession not in owners, f"Competing native owners for {accession}")
        owners[accession] = (path.relative_to(root).as_posix(), sha(raw), record)
    check(len(owners) == 9980, "Unexpected native registry inventory")
    return owners


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--canary", type=int, metavar="POSITION")
    parser.add_argument(
        "--corrected",
        action="store_true",
        help="Select the independently reviewed metadata correction",
    )
    args = parser.parse_args()
    root = args.root.resolve()
    report = root / REPORT
    current_bytes, rows, previous, original_rows = check_scope(root, args.corrected)
    owners = owner_inventory(root)
    registry = indexed(tsv((root / REGISTRY).read_bytes()), "mim_id")
    old_registry = indexed(tsv(git(root, "show", f"{BASE}:{REGISTRY}")), "mim_id")
    check(set(registry) == set(owners), "Active MIM record inventory differs from registry")
    retired = {r["mim_id"] for r in tsv((root / LIFECYCLE).read_bytes())}
    raw = (report / "december-dispositions.tsv").read_bytes()
    check(sha(raw) == OFFICIAL, "The public December release decision file differs")
    released = indexed(tsv(raw), "source_position")
    check(len(released) == len(previous), "Incomplete December decisions")
    policy = json.loads((report / "policy-review.json").read_bytes())
    check(
        policy["current_policy_sha256"] == sha((root / "MAPPING_SEMANTICS.md").read_bytes())
        and policy["previous_policy_sha256"]
        == sha(git(root, "show", f"{BASE}:MAPPING_SEMANTICS.md"))
        and policy["assessment"],
        "Mapping policy review does not bind both documents",
    )
    names = ["december-dispositions.tsv", "policy-review.json"]
    scoped = {}
    new_name = "corrected_new_rows.tsv" if args.corrected else "new_rows.tsv"
    for name, expected in (("changed_owners.tsv", 217), (new_name, 6606)):
        if args.canary and not (report / name).exists():
            continue
        table = indexed(tsv((report / name).read_bytes()), "source_position")
        check(
            len(table) == expected and scoped.keys().isdisjoint(table),
            "Scientific review scope differs",
        )
        scoped.update({k: (v, name) for k, v in table.items()})
        names.append(name)
    base_refs = {REGISTRY, LIFECYCLE, "MAPPING_SEMANTICS.md"} | {f"{REPORT}/{n}" for n in names}
    inputs = {p: sha((root / p).read_bytes()) for p in sorted(base_refs)}
    by_target = defaultdict(set)
    old_by_target = defaultdict(set)
    for row in rows:
        by_target[row["predicate_id"], row["object_id"]].add(row["subject_id"])
    for row in previous:
        old_by_target[row["predicate_id"], row["object_id"]].add(row["subject_id"])
    positions = [args.canary] if args.canary else range(1, len(rows) + 1)
    counts = Counter()
    decisions = []
    used = set()
    proofs = defaultdict(dict)
    record_inputs = {}
    for position in positions:
        row = rows[position - 1]
        key = str(position)
        sid = row["subject_id"]
        path, owner_hash, owner = owners[sid]
        record_inputs[path] = owner_hash
        fingerprint = native.row_sha256(row)
        original = released.get(key)
        evidence = {}
        if original:
            check(
                original["row_sha256"] == fingerprint
                and all(row[f] == original[f] for f in ("subject_id", "predicate_id", "object_id")),
                f"December owner or assertion mismatch at {key}",
            )
            if original["owner_record"] != path:
                archived = git(root, "show", f"{BASE}:{original['owner_record']}")
                check(
                    original["disposition"] == "WITHHOLD"
                    and sha(archived) == original["owner_record_sha256"]
                    and yaml.load(archived, Loader=yaml.CSafeLoader)["mim_id"] == sid,
                    f"Unsupported transfer between historical and current owners at {key}",
                )
                evidence["december_owner_record"] = original["owner_record"]
            evidence["december_disposition"] = original["disposition"]
            evidence["december_owner_sha256"] = original["owner_record_sha256"]
        if original and original["disposition"] == "WITHHOLD":
            disposition, reason = "WITHHOLD", original["review_reason"]
            kind = "december_withhold"
        elif original and original["owner_record_sha256"] == owner_hash:
            target = row["predicate_id"], row["object_id"]
            check(
                registry[sid] == old_registry[sid]
                and registry[sid]["status"] == "active"
                and sid not in retired,
                f"Changed permanent identity at {key}",
            )
            competitors = sorted(by_target[target] - old_by_target[target])
            evidence["new_competing_subjects"] = competitors
            if competitors:
                disposition, reason = (
                    "WITHHOLD",
                    "Another candidate subject now asserts the same predicate and target; resolve identity competition.",
                )
                kind = "new_competitor"
            else:
                disposition = "SUPPORTED"
                reason = "December supported this complete assertion. Current parsed and literal cells, effective predicate and metadata, permanent subject and owner bytes agree; no new subject claims the same predicate and object."
                kind = "unchanged_december_assertion"
        else:
            check(key in scoped, f"Missing required scientific review for row {key}")
            decision, evidence_name = scoped[key]
            check(
                all(decision[f] == row[f] for f in ("subject_id", "predicate_id", "object_id"))
                and decision["row_sha256"] == fingerprint
                and decision["owner_record"] == path
                and decision["owner_record_sha256"] == owner_hash,
                f"Stale row-specific review at {key}",
            )
            disposition, reason = decision["disposition"], decision["review_reason"]
            check(
                disposition in {"SUPPORTED", "WITHHOLD"} and reason.strip(),
                f"Missing decision at {key}",
            )
            evidence.update(
                review_table=f"{REPORT}/{evidence_name}", reviewed_source_position=position
            )
            if args.corrected and not original:
                preimage = native.row_sha256(original_rows[position - 1])
                check(
                    decision["original_row_sha256"] == preimage,
                    f"Incorrect correction preimage at {key}",
                )
                evidence["original_row_sha256"] = preimage
            kind = "changed_owner" if original else "new_assertion"
            used.add(key)
        if disposition == "SUPPORTED":
            check(
                owner.get("mapping_status") == "MAPPED"
                and owner["preferred_term"] == row["subject_label"]
                and registry[sid]["status"] == "active"
                and sid not in retired,
                f"Supported row lacks current subject identity at {key}",
            )
            native._safe_synonyms(row, owner)
            native._safe_identifiers(row)
        proof_path = f"{REPORT}/evidence/rows-{(position - 1) // 100:03d}.json"
        decision = {
            "source_position": position,
            "row_sha256": fingerprint,
            "owner_record": path,
            "disposition": disposition,
            "review_reason": reason,
            "review_evidence": proof_path,
            "evidence_key": key,
        }
        proofs[proof_path][key] = dict(
            row_sha256=fingerprint,
            owner_record=path,
            owner_record_sha256=owner_hash,
            disposition=disposition,
            review_reason=reason,
            review_scope=kind,
            **evidence,
        )
        decisions.append(decision)
        counts[kind, disposition] += 1
    if args.canary:
        output = root / ".temp/successor-review-canary" / f"row-{args.canary}.json"
        write_json(output, {"decision": decisions[0], "evidence": next(iter(proofs.values()))})
        print(output)
        return
    check(
        used == set(scoped), "Scientific rows were skipped or supplied for an unexpected position"
    )
    for name, entries in proofs.items():
        inputs[name] = write_json(root / name, {"entries": entries})
    for path, digest, _ in owners.values():
        if path not in record_inputs:
            inputs[path] = digest
    mapping = {
        "schema_version": 1,
        "owner_resolution": "registered-permanent-withholds/v1",
        "source_sssom": SOURCE,
        "source_sha256": sha(current_bytes),
        "inputs": inputs,
        "record_inputs": record_inputs,
        "decisions": decisions,
    }
    write_json(report / "mapping-review.json", mapping)
    print(json.dumps({f"{k}/{d}": n for (k, d), n in sorted(counts.items())}, sort_keys=True))


if __name__ == "__main__":
    main()
