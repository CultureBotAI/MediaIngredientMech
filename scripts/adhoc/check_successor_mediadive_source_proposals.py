"""Check 19 MediaDive proposals against the final MIM review and real graph, 2026-12-09.

Read frozen material proposals, provider catalogue, raw solutions and medium
detail, finalized KGX edges and native MIM Git objects. Print a material-level
review ledger for the KG-Microbe ingredient endpoint requirement (#1985).
"""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from review_successor_new_rows import canonical, compact, digest, git, indexed, require

from mediaingredientmech.export.reviewed_sssom import row_sha256

CURRENT = "783620bbf7b891aca8e849891b40f255c98f6e98"
OLD_TREE = "17eac22a4a30a0d0ed1f8d0c4e6a654ad6985ef2"
PINS = {
    "proposals": "101871ab555eddcec50275e3927db2e8a633f78fc5f84cdee93749c85cf9dadc",
    "catalogue": "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    "solutions": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "detail": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    "edges": "1f25f30e48eb47f1dc724f2ab90c8b79f89cbadd89bcd76bcf7f16db2a19cf58",
    "selected_edges": "a9bf662050de1dcb59d74d909d2845bc2ce4468f72817f83e5f417001c57e035",
    "review": "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2",
}


def read_input(path, field):
    raw = path.read_bytes()
    require(digest(raw) == PINS[field], f"Wrong {field} snapshot")
    return raw


def positions(solution):
    for ordinal, row in enumerate(solution.get("recipe", []), 1):
        yield f"mediadive.solution:{solution['id']}#recipe/{ordinal}", row


def graph_occurrences(args, sources):
    original, steps, counts = {}, {}, Counter()
    for outer, solution in json.loads(read_input(args.solutions, "solutions")).items():
        require(str(solution["id"]) == outer, "Mismatched original solution identifier")
        for key, row in positions(solution):
            if row.get("compound_id") in sources:
                require(key not in original, "Duplicate original position")
                original[key] = row
                steps[key] = solution.get("steps")
    for medium in json.loads(read_input(args.detail, "detail")).values():
        for solution in medium.get("solutions", []):
            for key, row in positions(solution):
                if key in original or row.get("compound_id") in sources:
                    require(original.get(key) == row, "Extra or changed medium-detail position")
                    require(
                        steps[key] == solution.get("steps"),
                        "Changed source instructions in repeated medium detail",
                    )
                    counts[key] += 1
    require(counts.keys() == original.keys(), "Missing original position in medium details")
    previous = read_endpoints(read_input(args.edges, "edges"), sources, original)
    selected = read_endpoints(read_input(args.selected_edges, "selected_edges"), sources, original)
    require(
        previous == selected, "The two finalized source transforms disagree on a selected endpoint"
    )
    totals = defaultdict(Counter)
    for key, endpoint in selected.items():
        totals[original[key]["compound_id"]][endpoint] += 1
    return original, steps, counts, totals


def read_endpoints(raw_edges, sources, original):
    endpoints = {}
    reader = io.StringIO(raw_edges.decode(), newline="")
    for edge in csv.DictReader(reader, delimiter="\t", quoting=csv.QUOTE_NONE):
        key = edge["source_assertion_id"]
        direct = edge["predicate"] == "biolink:has_part" and edge["subject"].startswith(
            "mediadive.solution:"
        )
        if (
            not direct
            and key not in original
            and not (key.startswith("mediadive.solution:") and "#recipe/" in key)
        ):
            continue
        raw = json.loads(edge["source_record"]) if edge["source_record"] else {}
        if raw.get("compound_id") not in sources and key not in original:
            continue
        require(
            direct
            and edge["subject"] == key.split("#")[0]
            and key not in endpoints
            and original.get(key) == raw
            and edge["object"],
            "Unbound, changed or duplicate original ingredient in graph",
        )
        endpoints[key] = edge["object"]
    require(endpoints.keys() == original.keys(), "Missing original occurrence in graph")
    return endpoints


def target_assertions(repo):
    raw = git(repo, "show", CURRENT + ":reports/successor_sssom_20261208/mapping-review.json")
    require(digest(raw) == PINS["review"], "Different final successor decisions")
    review = json.loads(raw)
    table = git(repo, "show", CURRENT + ":mappings/ingredient_mappings.sssom.tsv")
    require(
        digest(table) == review["source_sha256"] and len(review["decisions"]) == 9620,
        "Wrong canonical source",
    )
    exact = defaultdict(list)
    for position, (row, vote) in enumerate(
        zip(canonical(table)[1], review["decisions"], strict=True), 1
    ):
        require(
            vote["source_position"] == position and vote["row_sha256"] == row_sha256(row),
            "Unbound row",
        )
        if row["predicate_id"] == "skos:exactMatch":
            exact[row["object_id"]].append((row["subject_id"], vote))
    return exact, review["record_inputs"]


def check(args):
    all_proposals = indexed(json.loads(read_input(args.proposals, "proposals")), "source_id")
    require(len(all_proposals) == 19, "Unexpected proposed sources")
    selected = [all_proposals[args.only_source]] if args.only_source else all_proposals.values()
    catalogue = indexed(json.loads(read_input(args.catalogue, "catalogue"))["data"], "id")
    by_id = {int(p["source_id"].removeprefix("mediadive.ingredient:")): p for p in selected}
    original, steps, copies, endpoints = graph_occurrences(args, by_id)
    exact, record_inputs = target_assertions(args.repo)
    results = []
    for number, proposal in sorted(by_id.items()):
        key, mid, target = (proposal[k] for k in ("source_id", "mim_id", "chebi_id"))
        material = catalogue[number]
        require(
            digest(compact(material).encode()) == proposal["catalogue_row_sha256"]
            and target == "CHEBI:" + str(material["ChEBI"])
            and material["name"] == proposal["source_name"]
            and "cas:" + material["CAS-RN"] in proposal["secondary_evidence"]
            and proposal["prior_source_decision"] == "open",
            "Changed source materials or proposal",
        )
        path = proposal["published_owner_member"]
        old = git(args.repo, "show", OLD_TREE + ":" + path.removeprefix("data/ingredients/"))
        new = git(args.repo, "show", CURRENT + ":" + path)
        require(
            digest(old) == proposal["published_owner_sha256"]
            and digest(new) == record_inputs[path],
            "Changed owner path or bytes",
        )
        prev, cur = yaml.safe_load(old), yaml.safe_load(new)
        require(prev["mim_id"] == cur["mim_id"] == mid, "Different permanent owner")
        matches = [d for owner, d in exact[target] if owner == mid]
        require(
            len(matches) <= 1 and all(d["owner_record"] == path for d in matches),
            "Ambiguous owner decision",
        )
        coords = {k: r for k, r in original.items() if r["compound_id"] == number}
        require(
            coords and len(coords) == sum(endpoints[number].values()),
            "Incorrect material population",
        )
        old_names, names = prev.get("synonyms", []), cur.get("synonyms", [])
        append_only = names[: len(old_names)] == old_names
        results.append(
            {
                "source_key_sha256": digest(key.encode()),
                "mim_id": mid,
                "target": target,
                "native_primary": cur["identifier"],
                "preserves_previous_synonyms": append_only,
                "appended_synonym_types": (
                    sorted({n["synonym_type"] for n in names[len(old_names) :]})
                    if append_only
                    else None
                ),
                "owner_sha256": digest(new),
                "changed_owner_fields": sorted(
                    k for k in prev.keys() | cur.keys() if prev.get(k) != cur.get(k)
                ),
                "final_exact_position": matches[0]["source_position"] if matches else None,
                "final_exact_decision": matches[0]["disposition"] if matches else "NO_ROW",
                "supported_exact_owners": sorted(
                    {o for o, d in exact[target] if d["disposition"] == "SUPPORTED"}
                ),
                "occurrences": len(coords),
                "positions_with_parent_steps_and_no_row_qualifier": sum(
                    bool(steps[k])
                    and not (r.get("attribute") or "").strip()
                    and not (r.get("condition") or "").strip()
                    for k, r in coords.items()
                ),
                "positions_without_parent_steps_or_row_qualifier": sum(
                    not steps[k]
                    and not (r.get("attribute") or "").strip()
                    and not (r.get("condition") or "").strip()
                    for k, r in coords.items()
                ),
                "detail_copies": sum(copies[k] for k in coords),
                "emitted_endpoints": dict(sorted(endpoints[number].items())),
                "occurrences_with_attribute": sum(
                    bool((r.get("attribute") or "").strip()) for r in coords.values()
                ),
                "occurrences_with_condition": sum(
                    bool((r.get("condition") or "").strip()) for r in coords.values()
                ),
                "literal_name_disagreements": sum(
                    r["compound"] != material["name"] for r in coords.values()
                ),
                "source_review": "proposal",
                "catalogue_row_sha256": proposal["catalogue_row_sha256"],
            }
        )
    return {
        "current_mim_revision": CURRENT,
        "earlier_ingredient_git_tree": OLD_TREE,
        "prior_kg_microbe_revision": "5d731c0c55fb0061a9a3c3fe7d4a0648f2e15c66",
        "selected_kg_microbe_revision": "d21ac8155d52adbcaa11d0309e0a01b75ceb843f",
        "inputs": PINS,
        "proposals": results,
        "distinct_solutions": len({k.split("#")[0] for k in original}),
        "source_admissions_added": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "proposals", "catalogue", "solutions", "detail", "edges"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--selected-edges", type=Path, required=True)
    parser.add_argument("--only-source")
    print(json.dumps(check(parser.parse_args()), sort_keys=True, indent=2))
