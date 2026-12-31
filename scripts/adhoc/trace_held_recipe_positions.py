"""MIM #1999 and KG-Microbe #1985, 2026-12-31. Trace earlier holds to direct recipe positions.

Read the private successor queue, MediaDive edges, census and outstanding
cases, and the CultureMech parent index. Emit an offline JSON review aid.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

PINS = {
    "coverage": "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78",
    "queue": "c55ddfa71fe39bb1c357effd853b0b09142c565a3e14d9a68ef1da6711e60f08",
    "census": "220563a495b275bf436507968672a2b3b62aee59f8bb0a997c7480e25ec337b6",
    "cases": "b34eedd02eb674b0bfa929caf741cb03fb84152772ebf31d226c3b28c04ee066",
    "edges": "f2f6317265c6e09819faa2a5602971d7c619c2f132ba330766100c60008252db",
    "parents": "7c8df3e026d37349ed38f9c28045decef666249ea2de6c5d720b58c2ec8a5609",
}
PENDING = "missing_current_source_identity_review"
PILOT = "mediadive.ingredient:4"
LEDGERS = ("water-118.json", "water-5.json", "material.json", "nacl.json", "iron.json")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def capture(args):
    result = {}
    for name, expected in PINS.items():
        data = getattr(args, name).read_bytes()
        require(hashlib.sha256(data).hexdigest() == expected, f"Changed {name} input")
        result[name] = data.decode()
    return result


def holds(queue):
    by_owner = defaultdict(list)
    by_target = defaultdict(list)
    draft_exact = defaultdict(list)
    for row in queue:
        require(row["status"] == "UNDECIDED", "Unexpected trial decision")
        if row["prior_disposition"] == "NO_PRIOR_ROW":
            continue
        item = {
            name: row[name]
            for name in (
                "subject_id",
                "object_id",
                "predicate_id",
                "prior_disposition",
                "previous_position",
                "trial_position",
                "reason",
                "obligation",
            )
        }
        if row["prior_disposition"] == "WITHHOLD":
            by_owner[row["subject_id"]].append(item)
            by_target[row["object_id"]].append(item)
        elif row["prior_disposition"] == "SUPPORTED" and row["predicate_id"] == "skos:exactMatch":
            draft_exact[row["object_id"]].append(item)
    return by_owner, by_target, draft_exact


def compare(case, by_owner, by_target, draft_exact):
    # The earlier coverage file and the release review are distinct ledgers.
    leads = set(case["prior_candidates"]) | set(case["prior_holds"])
    if case["prior_verified_mim_id"]:
        leads.add(case["prior_verified_mim_id"])
    target = case["endpoint"]
    linked = [row for owner in sorted(leads) for row in by_owner.get(owner, [])]
    same = [row for row in linked if row["object_id"] == target]
    other = [row for row in by_target.get(target, []) if row["subject_id"] not in leads]
    if any(row["predicate_id"] == "skos:exactMatch" for row in same):
        scope = "same_pair_exact"
    elif same:
        scope = "same_pair_nonexact_only"
    elif other:
        scope = "target_only"
    elif linked:
        scope = "owner_only"
    else:
        scope = "no_overlap"
    return {
        "scope": scope,
        "same_pair": same,
        "other_targets": [row for row in linked if row["object_id"] != target],
        "other_owners": other,
        "draft_supported_exact": draft_exact.get(target, []),
    }


def source_basis(table, cases):
    """Keep the target used to discover a lead visible, including possible circular evidence."""
    coverage = {}
    for row in table:
        if row["producer"] == "MediaDive":
            require(row["source_id"] not in coverage, "Duplicate source coverage")
            coverage[row["source_id"]] = row
    for (sid, target), case in cases.items():
        row = coverage[sid]
        require(
            row["source_decision"] == case["prior_source_decision"]
            and row["verified_mim_id"] == case["prior_verified_mim_id"]
            and json.loads(row["candidate_mim_ids"]) == case["prior_candidates"]
            and json.loads(row["withheld_mim_ids"]) == case["prior_holds"],
            f"Coverage mismatch at {sid}",
        )
        case["prior_owner_evidence"] = row["owner_evidence"]
        case["prior_source_targets"] = json.loads(row["source_target_ids"])
        case["endpoint_in_prior_targets"] = target in case["prior_source_targets"]


def pending_index(cases):
    positions = {}
    for (sid, target), case in cases.items():
        require(len(case["references"]) == case["occurrences"], "Missing references")
        for ref in case["references"]:
            coord = ref["coordinate"]
            require(coord not in positions, f"Duplicate reference {coord}")
            positions[coord] = sid, target, ref
    return positions


def match_positions(edges, cases, parents, selected):
    pending = pending_index(cases)
    seen = set()
    grouped = defaultdict(list)
    for line, row in enumerate(edges, 2):
        coord = row["source_assertion_id"]
        if (
            row["predicate"] != "biolink:has_part"
            or "#recipe/" not in coord
            or not row["source_record"]
        ):
            continue
        raw = row["source_record"]
        source = json.loads(raw)
        if source.get("compound_id") is None:
            continue
        sid = f"mediadive.ingredient:{source['compound_id']}"
        if selected and sid != selected:
            continue
        parent = row["subject"]
        target = row["object"]
        require(
            coord.startswith(parent + "#recipe/") and coord not in seen, f"Bad coordinate {coord}"
        )
        seen.add(coord)
        origin = parents[parent]
        ids = origin["direct_records"]
        require((origin["status"], len(ids)) in {("one", 1), ("unlinked", 0)}, "Parent mismatch")
        ref = {
            "coordinate": coord,
            "label": source.get("compound"),
            "line": line,
            "source_record_sha256": hashlib.sha256(raw.encode()).hexdigest(),
        }
        open_case = pending.pop(coord, None)
        if open_case is not None:
            require(open_case == (sid, target, ref), f"Evidence mismatch at {coord}")
        grouped[sid, target, open_case is not None].append(
            dict(**ref, culturemech_parent=ids[0] if ids else "", attribute=source.get("attribute"))
        )
    require(not pending, "Pending coordinate missing from edges")
    return grouped


def reconcile(census, groups, cases, indexes):
    results = []
    for entry in census:
        key = entry["source_id"], entry["endpoint"]
        require(
            entry["identity_evidence"]
            in {PENDING, "reviewed_permanent_mim", "reviewed_exact_same_material"},
            f"Unknown evidence at {key}",
        )
        outstanding = entry["identity_evidence"] == PENDING
        positions = groups.pop((*key, outstanding), [])
        require(positions and len(positions) == entry["occurrences"], f"Census mismatch at {key}")
        detail = dict(entry, positions=positions)
        if outstanding:
            case = cases.pop(key)
            require(all(case[k] == v for k, v in entry.items()), "Case mismatch")
            detail.update({k: v for k, v in case.items() if k != "references"})
            detail.update(compare(case, *indexes))
        results.append(detail)
    require(not groups and not cases, "Incomplete census")
    return sorted(results, key=lambda r: (-r["occurrences"], r["source_id"], r["endpoint"]))


def verified_selection(census, ledgers, jcm, selected):
    """Confirm reviewed positions positively, even for identical source and endpoint pairs."""
    signatures = {
        a["filename"]: a["sha256"]
        for a in census["ingredient_input_manifest"]["artifacts"].values()
    }
    signatures["source-ledger.tsv"] = census["selected_mapping_and_review_sha256"][
        "reviewed_jcm_403_source_ledger"
    ]
    reviewed = {}

    def add(coord, source, target, digest, name):
        if selected and selected != source:
            return
        require(coord not in reviewed, f"Overlapping reviews at {coord}")
        reviewed[coord] = (source, target, digest, name)

    for name in (*LEDGERS, "source-ledger.tsv"):
        raw = (jcm if name == "source-ledger.tsv" else ledgers / name).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == signatures[name], f"Changed {name}")
        if name == "source-ledger.tsv":
            for r in csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"):
                add(
                    r["source_assertion_id"],
                    r["source_id"],
                    r["kgm_id"],
                    r["complete_source_row_sha256"],
                    name,
                )
            continue
        packet = json.loads(raw)
        for item in packet["coverage"]:
            if (item["scope"], item["disposition"]) != ("SELECTED", "SUPPORTED"):
                continue
            target = item["owner_id"].replace("MIM:", "MIM.ingredient:", 1)
            if name == "iron.json":
                (assertion,) = packet["final_mapping"]["owner_assertions"]
                require(
                    assertion["predicate"] == "skos:exactMatch"
                    and assertion["disposition"] == "SUPPORTED",
                    "Invalid iron mapping",
                )
                target = assertion["object"]
            add(item["coordinate"], packet["source_id"], target, item["source_row_sha256"], name)
    return reviewed, {k: signatures[k] for k in (*LEDGERS, "source-ledger.tsv")}


def check_reviewed(results, reviewed):
    for group in results:
        if group["identity_evidence"] == PENDING:
            continue
        for pos in group["positions"]:
            coord = pos["coordinate"]
            witness = reviewed.pop(coord, None)
            require(
                witness
                and witness[:3]
                == (group["source_id"], group["endpoint"], pos["source_record_sha256"]),
                f"Review mismatch at {coord}",
            )
            pos["review_file"] = witness[3]
    require(not reviewed, "Reviewed coordinates missing or marked open")


def summarize(results):
    counts = defaultdict(Counter)
    for row in results:
        pending = row["identity_evidence"] == PENDING
        linked = sum(bool(p["culturemech_parent"]) for p in row["positions"])
        for group in (
            "all",
            "open" if pending else "reviewed",
            row.get("scope", row["identity_evidence"]),
        ):
            counts[group].update(
                groups=1,
                positions=row["occurrences"],
                with_parent=linked,
                without_parent=row["occurrences"] - linked,
            )
    return dict(counts)


def run(data, selected, ledgers, jcm):
    indexes = holds(csv.DictReader(io.StringIO(data["queue"]), delimiter="\t"))
    census = json.loads(data["census"])
    require(census["source_members"]["edges.tsv"]["sha256"] == PINS["edges"], "Wrong source")
    rows = [r for r in census["curation_rows"] if not selected or r["source_id"] == selected]
    parents = {}
    for line in data["parents"].splitlines():
        r = json.loads(line)
        if r["kind"] == "mediadive.solution":
            require(r["source"] not in parents, "Duplicate parent")
            parents[r["source"]] = r
    cases = {}
    for line in data["cases"].splitlines():
        r = json.loads(line)
        if not selected or r["source_id"] == selected:
            key = r["source_id"], r["endpoint"]
            require(key not in cases, "Duplicate case")
            cases[key] = r
    source_basis(csv.DictReader(io.StringIO(data["coverage"]), delimiter="\t"), cases)
    edges = csv.DictReader(io.StringIO(data["edges"]), delimiter="\t", quoting=csv.QUOTE_NONE)
    groups = match_positions(edges, cases, parents, selected)
    results = reconcile(rows, groups, cases, indexes)
    require(results, "Empty selection")
    reviewed, signatures = verified_selection(census, ledgers, jcm, selected)
    check_reviewed(results, reviewed)
    return {
        "inputs": PINS,
        "review_inputs": signatures,
        "pilot": selected,
        "assignment_authorized": False,
        "counts": summarize(results),
        "groups": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--ledgers", type=Path, required=True)
    parser.add_argument("--jcm", type=Path, required=True)
    args = parser.parse_args()
    report = run(capture(args), None if args.all else PILOT, args.ledgers, args.jcm)
    json.dump(report, sys.stdout, sort_keys=True, allow_nan=False)
    print()


if __name__ == "__main__":
    main()
