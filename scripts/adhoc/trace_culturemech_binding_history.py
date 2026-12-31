"""MIM #1453 and CultureMech #687, 2026-12-31. Compare v3 mentions to frozen binding decisions.

Inputs are a separately verified CultureMech bundle, the historical source
queue, inventory and review. Output is private evidence without assignments.
"""

import argparse
import csv
import hashlib
import io
import json
import shutil
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from mediaingredientmech.intake import culturemech as native
from mediaingredientmech.review_claims import payload_sha256

PRODUCER = "94980c9b45eda804bf674e2e157735ee1b1ee592"
LABEL_INDEX = "4765c45d026f7f8e83e056043efb16f8f736e1a871eb168b151092ca2c934ae5"
FULL_INPUTS = "3ecd9ef39c3ce1edfb88b21db7efaef5d1152eac02c40cdc4a1723f5cfe43dc9"
PILOT_INPUTS = "167e93313b694628cbe3a9de380d60a2bd98efa8fcfd75af769f2dd8e927e131"
POSITIONS = "3af702bb69e513022d05d9cdb89b621e5aa799682f5613de1317a30b822695f8"
COUNTS = ("positive_occurrences", "context_only_mentions", "held_source_mentions")
REVIEW = native.ROOT / "reports/culturemech_intake_1453/final-source-binding-review-v3-r2"
PINS = {
    "queue": "d13433daddd156a34f55bcd2f12dd66f1de4cdb53c63159b92638e1a0c9773ce",
    "inventory": "762a3c63e0ae63340265da0c0736b14caf10ef8750a1f73c9b9bb2345ede30f4",
    "review": "b548dbcb6271f59083693da632a2318bfbbf868b5b2a208e86a77bb4ae77fa4a",
    "evidence": "29f657c8d14392dbb7c821c18d5c518ce5ab798ea3118f0cec9ce4b708f0362e",
}
PRODUCTS = {
    "ingredient_aggregation_errors.tsv": "4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b",
    "ingredient_occurrences.tsv": "13fb54900815c5e490ce77f79b2f4cbc9f5d441b5ef66083e7ab014ea129ac00",
    "ingredients_list.tsv": "73f7d14e6086f345fbbeee89340f19ea6c3ab2069abebd24fe975e666969b32f",
    "mapped_ingredients.yaml": "9f1a42e83095f9e2c1be5d79e3f9c3c43253c7af29ca42fd1f4dea08f6cd2295",
    "unmapped_ingredients.yaml": "024b0cf6dba81ae1be6b2e127f287d56d9b9ca4667ed296e3f049712948b722a",
    "variant_ingredient_changes.tsv": "f94e545aa120e35b061e7ee5f93140e3fb06349b05c401ed2b5fb94517a355da",
    "variant_ingredient_holds.tsv": "bd8a0e9ec08bbdaa2d4d1ad53c5e432d0a254f50d2b53ec7d20738077458e95b",
}
PILOT = {
    "ingredient_aggregation_errors.tsv": "4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b",
    "ingredient_occurrences.tsv": "ae00f858eaedd05a8370b45d7686c74022e7f6a907cec29b430ff9a9966a03f0",
    "ingredients_list.tsv": "941dbac35b6e246e8f0f710ea23ed5616d5bc6df22879c8f45203dcc9346c8b1",
    "mapped_ingredients.yaml": "3a8f30ea07dae50e4f734a3a7d022c5c0e51c67c6cffa3fdd250cac9e5b94cd8",
    "unmapped_ingredients.yaml": "b1debcff2ff9be04e4cbd1d4843f959265b2429b53fd1bc792288035c1b483b9",
    "variant_ingredient_changes.tsv": "4924d89342304a5cd0aa3bd02d23f4bfbc1bd1fc9f099c21a389f04c4115a131",
    "variant_ingredient_holds.tsv": "9e137dba68bea77e4db622e0337569a77333609179366fede427bd894f63af78",
}
MENTIONS = {
    "source-mentions.tsv": "836e0b9e4cc13f6f3cbd997fe081830f5236c90002e72327cd8a5c299a1dc9f7",
    "source-held-mentions.tsv": "46dbbf5ad1ae46fbe6111454c2692f2a4d7e57c2ed3d6f7f7bd7e0a0f5b3b467",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def require_regular(path):
    require(path.is_file() and not path.is_symlink(), f"Nonregular input: {path.name}")


def read_pinned(path, pin):
    require_regular(path)
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == pin, f"Input changed: {path.name}")
    return raw.decode()


def index(rows, key):
    result = {}
    for row in rows:
        require(row[key] and row[key] not in result, f"Duplicate or empty {key}")
        result[row[key]] = row
    return result


def history(queue, inventory, decisions, evidence):
    """Validate the join on both the original case ID and the later KG-Microbe source key."""
    sources = index((r for r in inventory if r["producer"] == "CultureMech"), "source_id")
    earlier = index(decisions, "case_id")
    entries = index(queue, "case_id")
    require(entries.keys() == earlier.keys() == evidence.keys(), "Review membership changed")
    history_rows = {}
    for key, row in entries.items():
        decision = earlier[key]
        proof = evidence[key]
        source_id = row["combined_source_id"]
        source = sources.pop(source_id, None)
        require(source is not None, "Missing or reused source key")
        status = decision["disposition"]
        require(
            status in {"WITHHOLD", "SUPPORTED"}
            and status
            == proof["disposition"]
            == row["old_disposition"]
            == source["cm_historical_decision"]
            and decision["evidence_key"] == key
            and decision["row_sha256"] == proof["row_sha256"]
            and decision["owner_record"] == proof["owner_record"] == row["historical_owner"]
            and proof["owner_record_sha256"] == row["old_owner_sha256"]
            and payload_sha256(decision)
            == row["binding_decision_sha256"]
            == source["cm_decision_sha256"]
            and row["binding_row_sha256"] == source["cm_binding_row_sha256"],
            f"Different historical evidence for {key}",
        )
        owner = source["cm_historical_owner_mim_id"]
        require(
            not owner
            or (
                status == "SUPPORTED"
                and source["cm_original_owner_sha256"] == row["old_owner_sha256"]
            ),
            "Unexpected continuity link",
        )
        history_rows[key] = {
            "source_id": source_id,
            "historical_decision": status,
            "historical_owner_path": row["historical_owner"],
            "historical_owner_sha256": row["old_owner_sha256"],
            "historical_canonical_sha256": decision.get("canonical_row_sha256", ""),
            "earlier_continuity_id": owner,
            "earlier_reviewed_owner_sha256": source["cm_reviewed_owner_sha256"],
            "earlier_owner_comparison": source["cm_owner_comparison"],
            "prior_mentions": int(row["occurrences"]),
            "review_basis": (
                "eligibility_gate"
                if proof["review_coverage"].get("kind") == "native_canonical_eligibility_gate"
                else "authored"
            ),
        }
    require(not sources, "Unaccounted source keys")
    return history_rows


def read_history(args):
    return history(
        csv.DictReader(io.StringIO(read_pinned(args.queue, PINS["queue"])), delimiter="\t"),
        csv.DictReader(io.StringIO(read_pinned(args.inventory, PINS["inventory"])), delimiter="\t"),
        json.loads(read_pinned(REVIEW / "binding-review.json", PINS["review"]))["decisions"],
        json.loads(read_pinned(REVIEW / "binding-evidence.json", PINS["evidence"]))["entries"],
    )


def check_manifest(manifest, products, full):
    require(
        manifest["contract"] == "culturemech-direct-ingredients-v3"
        and manifest["scope"] == ("full_catalog_direct_ingredients" if full else "subset")
        and manifest["status"] == "CANDIDATE"
        and manifest["integrated_release"] is False
        and manifest["git"]["dirty"] is False
        and manifest["git"]["commit"] == PRODUCER
        and manifest["mim_label_index"]["sha256"] == LABEL_INDEX
        and manifest["counts"]["errors"] == 0
        and manifest["counts"]["scanned_records"]
        == len(manifest["inputs"])
        == (15915 if full else 1)
        and {k: v["sha256"] for k, v in manifest["products"].items()} == products,
        "Wrong scope or changed v3 products",
    )
    require(
        payload_sha256(manifest["inputs"]) == (FULL_INPUTS if full else PILOT_INPUTS),
        "Changed CultureMech source ledger",
    )


def collect(bundle, manifest, stage, full):
    products = PRODUCTS if full else PILOT
    check_manifest(manifest, products, full)
    with tempfile.TemporaryDirectory(dir=stage) as temp:
        private = Path(temp)
        for name, expected in products.items():
            require_regular(bundle / name)
            shutil.copyfile(bundle / name, private / name)
            require(
                native.fingerprint(private / name)
                == {"sha256": expected, "bytes": manifest["products"][name]["bytes"]},
                f"Different {name}",
            )
        cases = native.collect_cases(private, stage, manifest)
        cases.extend(native.collect_held_cases(private, stage, manifest))
    fingerprints = {name: native.fingerprint(stage / name)["sha256"] for name in MENTIONS}
    if full:
        require(fingerprints == MENTIONS, "Historical mention bytes differ")
    else:
        require(
            {r["recipe_id"] for c in cases for r in c["source_mentions"]} == {"CultureMech:012716"},
            "Wrong pilot",
        )
    return index(cases, "case_id"), fingerprints


def compare(cases, prior, full):
    require(cases and cases.keys() <= prior.keys(), "Unknown or empty case set")
    if full:
        require(cases.keys() == prior.keys(), "Missing cases")
    for key in sorted(cases):
        case = cases[key]
        context = case["context"]
        record = prior[key]
        counts = {name: case[name] for name in COUNTS}
        require(payload_sha256(context) == key, "Changed mention context")
        require(
            not counts["held_source_mentions"] or not counts["positive_occurrences"],
            "Held mention counted as presence",
        )
        require(sum(counts.values()) == len(case["source_mentions"]), "Mention mismatch")
        if full:
            require(sum(counts.values()) == record["prior_mentions"], "Changed case size")
        yield {
            "case_id": key,
            "label": context["preferred_term"],
            "producer_target": context["resolved_identifier"],
            **counts,
            **record,
            "assignment_authorized": "false",
        }


def totals(rows):
    result = {}
    for row in rows:
        group = row["historical_decision"] + "/" + row["review_basis"]
        counts = result.setdefault(
            group, dict.fromkeys(("cases", "cases_with_earlier_id", *COUNTS), 0)
        )
        counts["cases"] += 1
        counts["cases_with_earlier_id"] += bool(row["earlier_continuity_id"])
        for name in COUNTS:
            counts[name] += row[name]
    return result


def compare_positions(positions, mentions, cases, manifest):
    """Test one-based recipe slots against zero-based components. Never realign on label."""
    selected = {}
    for position in positions:
        parent, number = position["coordinate"].split("#recipe/")
        path = position["parent_path"].removeprefix("data/normalized_yaml/")
        if manifest["scope"] == "subset" and path not in manifest["inputs"]:
            continue
        require(
            parent == position["parent_source"]
            and manifest["inputs"][path]["sha256"] == position["parent_sha256"],
            "Changed parent evidence",
        )
        key = (position["culturemech_parent"], path, str(int(number) - 1))
        require(key not in selected, "Duplicate position")
        selected[key] = position
    require(selected, "Empty position comparison")
    parents = {key[:2] for key in selected}
    by_provider = defaultdict(list)
    slots = {}
    for row in mentions:
        key = row["recipe_id"], row["source_path"], row["component_index"]
        if (
            key[:2] in parents
            and row["component_field"] == "composition"
            and row["record_class"] == "SolutionRecipe"
            and row["source_product"] == "ingredient_occurrences.tsv"
            and row["counts_as_presence"] == "true"
            and not row["variant_index"]
        ):
            require(key not in slots, "Duplicate component")
            slots[key] = row
            if row["source_compound_id"]:
                by_provider[(*key[:2], row["source_compound_id"])].append(row)
    for key, original in selected.items():
        slot = slots.get(key, {})
        provider = original["source_id"].replace("mediadive.ingredient:", "mediadive.compound:")
        matches = by_provider[(*key[:2], provider)]
        if not slot:
            result = "no_component"
        elif slot["source_compound_id"]:
            result = (
                "same_provider_number"
                if provider == slot["source_compound_id"]
                else "different_provider_number"
            )
        elif (
            original["historical_endpoint"]
            and original["historical_endpoint"] == slot["local_identifier"]
        ):
            result = "endpoint_only"
        else:
            result = "no_provider_number"
        case = cases[slot["case_id"]] if slot else {}
        yield {
            **original,
            "comparison": result,
            "tested_component_index": key[2],
            **{
                "slot_" + field: slot.get(field, "")
                for field in (
                    "preferred_term",
                    "source_compound_id",
                    "local_identifier",
                    "resolved_identifier",
                    "resolution_source",
                    "source_row",
                    "case_id",
                )
            },
            "slot_historical_decision": case.get("historical_decision", ""),
            "provider_occurrences_in_parent": len(matches),
            "provider_component_indices": "|".join(r["component_index"] for r in matches),
            "provider_occurrence_rows": "|".join(r["source_row"] for r in matches),
            "provider_case_ids": "|".join(r["case_id"] for r in matches),
            "assignment_authorized": "false",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("bundle", "queue", "inventory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument(
        "--positions", type=Path, help="Pinned KG-Microbe competing-owner coordinates"
    )
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    protected = [args.bundle, args.queue, args.inventory, REVIEW]
    if args.positions is not None:
        protected.append(args.positions)
    native.output_preflight(args.output, protected)
    manifest = json.loads(read_pinned(args.bundle / "manifest.json", args.manifest_sha256))
    prior = read_history(args)
    with native.staging(args.output) as stage:
        cases, mentions = collect(args.bundle, manifest, stage, args.full)
        rows = list(compare(cases, prior, args.full))
        native.write_tsv(stage / "history.tsv", list(rows[0]), rows)
        summary = {
            "scope": manifest["scope"],
            "producer_revision": manifest["git"]["commit"],
            "source_ledger_sha256": payload_sha256(manifest["inputs"]),
            "manifest_sha256": args.manifest_sha256,
            "inputs": PINS,
            "mentions": mentions,
            "earlier_mentions_verified": args.full,
            "cases": len(rows),
            "by_historical_decision": totals(rows),
            "history_sha256": native.fingerprint(stage / "history.tsv")["sha256"],
            "assignment_authorized": False,
        }
        if args.positions:
            positions = csv.DictReader(
                io.StringIO(read_pinned(args.positions, POSITIONS)), delimiter="\t"
            )
            with (stage / "source-mentions.tsv").open(encoding="utf-8", newline="") as stream:
                compared = list(
                    compare_positions(
                        positions, csv.DictReader(stream, delimiter="\t"), prior, manifest
                    )
                )
            native.write_tsv(stage / "positions.tsv", list(compared[0]), compared)
            summary["positions_input_sha256"] = POSITIONS
            summary["positions_sha256"] = native.fingerprint(stage / "positions.tsv")["sha256"]
            summary["slot_comparison"] = Counter(row["comparison"] for row in compared)
            summary["by_provider_multiplicity"] = Counter(
                str(row["provider_occurrences_in_parent"]) for row in compared
            )
        native.write_json(stage / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
