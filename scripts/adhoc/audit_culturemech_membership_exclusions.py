"""Reconcile December's 56 excluded identifiers with exact MIM records, SSSOM rows and recipe IDs.

Inputs are #1784 membership artifacts, committed MIM/CM snapshots; outputs are evidence only.
Serves #880 and #1784, 2026-12-09. No source binding or owner edits.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from scripts import reviewed_recipe_membership as membership

MIM = "acdf08af9636b700d1d177fe8c191503621d2088"
CM = "13c710defa9eddf17dab531f40b915e449f68663"
CATALOG = "ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b"
UNKNOWN = "b1f716a3b8bd81b143dd6c0674cc32b2b733bddca68857f4d50df2d8ace77c86"
SSSOM = "mappings/ingredient_mappings.sssom.tsv"
DECISIONS = "reports/successor_sssom_20261208/mapping-review.json"
REVIEW_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
RECIPE_CATALOG = "data/culturemech_recipe_catalog.tsv"
ROOT = Path(__file__).resolve().parents[2]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def curie_key(value):
    prefix, separator, local = str(value or "").strip().partition(":")
    return (prefix.casefold(), local) if separator else None


def verify(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(root, *args, data=None):
    return subprocess.run(
        ["git", "-C", str(root), *args], input=data, stdout=subprocess.PIPE, check=True
    ).stdout


def tsv(raw):
    return csv.DictReader(
        (line for line in io.StringIO(raw.decode(), newline="") if not line.startswith("#")),
        delimiter="\t",
    )


def occurrence_groups(source_dir, scope, ids):
    names = {i: defaultdict(lambda: [0, set()]) for i in ids}
    source_owners = {i: defaultdict(set) for i in ids}
    for row, endpoint, explicitly_selected in membership.occurrences(
        source_dir / "ingredient_occurrences.tsv", scope
    ):
        rid = (row.get("recipe_id") or "").strip()
        if endpoint in names and rid:
            verify(
                not explicitly_selected, "unknown identifier selected by an accepted source group"
            )
            item = names[endpoint][row["preferred_term"]]
            item[0] += 1
            item[1].add(rid)
            for field in (
                "local_identifier",
                "source_compound_id",
                "mim_ontology_id_diagnostic",
                "resolved_identifier",
            ):
                value = (row.get(field) or "").strip()
                if re.fullmatch(r"MIM:[0-9]{7}", value):
                    source_owners[endpoint][field].add(value)
    return names, source_owners


def owner_records():
    # Read the trusted Git objects once without creating a second data checkout.
    entries = []
    for entry in git(ROOT, "ls-tree", "-rz", MIM, "--", "data/ingredients").split(b"\0"):
        if not entry:
            continue
        meta, path = entry.split(b"\t", 1)
        mode, kind, oid = meta.split()
        verify(
            mode == b"100644" and kind == b"blob" and path.endswith(b".yaml"),
            "unexpected owner entry",
        )
        entries.append((path.decode(), oid))
    verify(len(entries) == 9980, "wrong owner population")
    stream = io.BytesIO(
        git(
            ROOT,
            "cat-file",
            "--batch",
            data=b"".join(oid + b"\n" for _, oid in entries),
        )
    )
    for path, oid in entries:
        returned, kind, size = stream.readline().split()
        verify(returned == oid and kind == b"blob", "wrong owner object")
        raw = stream.read(int(size))
        verify(stream.read(1) == b"\n", "incomplete owner object")
        yield path, raw
    verify(not stream.read(), "unexpected extra owner")


def native_evidence(ids, labels):
    direct, named, owners, inventory = defaultdict(list), defaultdict(list), {}, {}
    selected = {curie_key(value): value for value in ids}
    for path, raw in owner_records():
        record = yaml.load(raw, Loader=yaml.CSafeLoader)
        mid = record["mim_id"]
        verify(mid not in owners, "duplicate permanent owner")
        inventory[path] = sha(raw)
        owners[mid] = {
            "mim_id": mid,
            "preferred_term": record["preferred_term"],
            "identifier": record["identifier"],
            "mapping_status": record.get("mapping_status"),
            "inventory_categories": record.get("inventory_categories") or [],
            "owner_path": path,
            "owner_sha256": inventory[path],
        }

        def identifier(value, field, qualifier=None, *, owner=mid):
            source_id = selected.get(curie_key(value))
            if source_id is not None:
                direct[source_id].append(
                    {"owner": owner, "field": field, "value": value, "qualifier": qualifier}
                )

        identifier(record["identifier"], "identifier")
        for alias in record.get("legacy_identifiers") or []:
            identifier(alias, "legacy_identifiers")
        mapping = record.get("ontology_mapping") or {}
        identifier(
            mapping.get("ontology_id"),
            "ontology_mapping",
            mapping.get("mapping_quality"),
        )
        for mapping in record.get("additional_ontology_mappings") or []:
            identifier(
                mapping.get("ontology_id"),
                "additional_ontology_mappings",
                {
                    k: mapping[k]
                    for k in ("predicate_id", "review_status", "mapping_quality")
                    if k in mapping
                },
            )
        cas = (record.get("chemical_properties") or {}).get("cas_rn")
        if cas:
            identifier("cas:" + str(cas), "chemical_properties.cas_rn")
        for form in record.get("supplied_form") or []:
            if form.get("cas_rn"):
                identifier(
                    "cas:" + str(form["cas_rn"]), "supplied_form.cas_rn", form.get("form_label")
                )
        if record["preferred_term"] in labels:
            named[record["preferred_term"]].append({"owner": mid, "field": "preferred_term"})
        for synonym in record.get("synonyms") or []:
            if (
                synonym.get("synonym_type") in {"EXACT", "EXACT_SYNONYM"}
                and synonym.get("synonym_text") in labels
            ):
                named[synonym["synonym_text"]].append(
                    {"owner": mid, "field": "synonyms." + synonym["synonym_type"]}
                )
    verify(
        sha(compact(inventory).encode()) == CATALOG,
        "December native owner hash differs",
    )
    return direct, named, owners


def decision_rows(ids, owners, canonical, dispositions):
    result = defaultdict(list)
    verify(sha(dispositions) == REVIEW_SHA, "current mapping review differs")
    ledger = json.loads(dispositions)
    evidence = {}
    selected = {curie_key(value): value for value in ids}
    n = 0
    for n, (row, decision) in enumerate(zip(tsv(canonical), ledger["decisions"], strict=True), 1):
        mid = row["subject_id"]
        owner = owners[mid]
        verify(
            int(decision["source_position"]) == n
            and decision["row_sha256"] == sha(compact(row).encode())
            and owner["owner_path"] == decision["owner_record"],
            f"canonical decision mismatch at {n} ({mid}, {row['object_id']}), actual row hash {sha(compact(row).encode())}, recorded {decision['row_sha256']}",
        )
        object_key = curie_key(row["object_id"])
        objects = {selected[object_key]} if object_key in selected else set()
        tokens = [token.strip() for token in (row.get("other") or "").split("|") if token.strip()]
        aliases = {selected[curie_key(token)] for token in tokens if curie_key(token) in selected}
        if objects or aliases:
            shard = decision["review_evidence"]
            if shard not in evidence:
                raw = git(ROOT, "show", MIM + ":" + shard)
                verify(sha(raw) == ledger["inputs"][shard], "changed owner evidence " + shard)
                evidence[shard] = json.loads(raw)["entries"]
            proof = evidence[shard][decision["evidence_key"]]
            verify(
                all(proof[k] == decision[k] for k in ("owner_record", "row_sha256", "disposition"))
                and proof["owner_record_sha256"] == owner["owner_sha256"],
                f"current owner proof differs at {n}",
            )
            for target in sorted(objects | aliases):
                result[target].append(
                    {
                        "position": n,
                        "row_sha256": decision["row_sha256"],
                        "owner": mid,
                        "predicate": row["predicate_id"],
                        "object_id": row["object_id"],
                        "object_label": row["object_label"],
                        "matched_alias_tokens": [
                            token for token in tokens if curie_key(token) == curie_key(target)
                        ],
                        "matched_surfaces": [
                            name
                            for name, values in (("object_id", objects), ("other", aliases))
                            if target in values
                        ],
                        "disposition": decision["disposition"],
                        "public_review_evidence": shard,
                        "evidence_key": decision["evidence_key"],
                    }
                )
    verify(n == 9620, "wrong canonical row population")
    return result


def disposition(recipe, rows, fields, names):
    if recipe:
        return "defer_culturemech_recipe"
    exact = {
        r["owner"]
        for r in rows
        if r["predicate"] == "skos:exactMatch"
        and r["disposition"] == "SUPPORTED"
        and "object_id" in r["matched_surfaces"]
    }
    if exact:
        return "supported_exact_one_owner" if len(exact) == 1 else "supported_exact_multiple_owners"
    if any(r["disposition"] == "WITHHOLD" for r in rows):
        return "withheld_mapping_without_supported_exact"
    if rows:
        if all("object_id" not in r["matched_surfaces"] for r in rows):
            return "supported_alias_without_canonical_object_match"
        return "supported_nonexact_only"
    if fields:
        return "native_identifier_field_without_canonical_row"
    if names:
        return "literal_owner_name_only"
    return "no_literal_native_or_canonical_match"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", required=True, type=Path)
    parser.add_argument("--culturemech", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--only", help="Run the same read-only pipeline for one real excluded ID")
    args = parser.parse_args()
    unknown = (args.source_dir / "culturemech_membership_unknown_ids.tsv").read_bytes()
    scope_raw = (args.source_dir / "reviewed-actual.json").read_bytes()
    verify(
        sha(unknown) == UNKNOWN and sha(scope_raw) == membership.RECEIPT_SHA,
        "unrecognized source report or receipt",
    )
    counts = {
        r["upstream_identifier"]: int(r["recipes_it_would_have_contributed"]) for r in tsv(unknown)
    }
    verify(
        len(counts) == 56 and (args.only is None or args.only in counts),
        "unknown exclusion selection",
    )
    ids = {args.only} if args.only else set(counts)
    scope = json.loads(scope_raw)
    producers = {}
    for name in (
        "scripts/reviewed_recipe_membership.py",
        "src/mediaingredientmech/utils/culturemech_occurrences.py",
        "src/mediaingredientmech/utils/wide_tsv.py",
    ):
        frozen = git(ROOT, "show", MIM + ":" + name)
        verify(
            frozen == (ROOT / name).read_bytes(), "native selector differs from the pinned revision"
        )
        producers[name] = sha(frozen)
    names, source_owners = occurrence_groups(args.source_dir, scope, ids)
    direct, named, owners = native_evidence(
        ids, {name for groups in names.values() for name in groups}
    )
    canonical = git(ROOT, "show", MIM + ":" + SSSOM)
    decisions = git(ROOT, "show", MIM + ":" + DECISIONS)
    mapped = decision_rows(ids, owners, canonical, decisions)
    catalog = git(args.culturemech, "show", CM + ":" + RECIPE_CATALOG)
    recipes = {r["culturemech_id"]: r for r in tsv(catalog) if r["culturemech_id"] in ids}
    rows, owner_ids, all_recipes = [], set(), set()
    for identifier in sorted(ids):
        labels = names[identifier]
        recipe_ids = set().union(*(recipe_ids for _, recipe_ids in labels.values()))
        verify(
            len(recipe_ids) == counts[identifier],
            "source recipe count differs for " + identifier,
        )
        all_recipes.update(recipe_ids)
        literal = {k: named[k] for k in sorted(labels) if named[k]}
        matches = mapped[identifier]
        fields = direct[identifier]
        found = {r["owner"] for r in fields + matches} | {
            r["owner"] for values in literal.values() for r in values
        }
        explicit = {field: sorted(values) for field, values in source_owners[identifier].items()}
        for values in explicit.values():
            verify(
                all(value in owners for value in values),
                "source references a noncurrent permanent ID",
            )
            found.update(values)
        owner_ids.update(found)
        recipe = recipes.get(identifier)
        rows.append(
            {
                "source_id": identifier,
                "distinct_recipes": len(recipe_ids),
                "occurrences": sum(n for n, _ in labels.values()),
                "source_names": {
                    k: {"occurrences": v[0], "distinct_recipes": len(v[1])}
                    for k, v in sorted(labels.items())
                },
                "culturemech_recipe": (
                    {
                        k: recipe[k]
                        for k in (
                            "display_name",
                            "file_path",
                            "lifecycle_status",
                            "successor_ids",
                        )
                    }
                    if recipe
                    else None
                ),
                "canonical_decisions": matches,
                "native_identifier_fields": fields,
                "literal_owner_names": literal,
                "original_occurrence_permanent_ids": explicit,
                "evidence_lane": disposition(recipe, matches, fields, literal),
                "distinct_candidate_owners": sorted(found),
            }
        )
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = (
        json.dumps(
            {
                "identifiers": rows,
                "candidate_owners": {mid: owners[mid] for mid in sorted(owner_ids)},
            },
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
        + "\n"
    ).encode()
    (args.output / "evidence.json").write_bytes(evidence)
    table = io.StringIO(newline="")
    writer = csv.writer(table, delimiter="\t", lineterminator="\n")
    writer.writerow(
        [
            "source_id",
            "distinct_recipes",
            "occurrences",
            "evidence_lane",
            "candidate_mim_ids",
            "canonical_positions",
            "culturemech_recipe",
            "source_names_and_counts",
        ]
    )
    for row in rows:
        writer.writerow(
            [
                row["source_id"],
                row["distinct_recipes"],
                row["occurrences"],
                row["evidence_lane"],
                "|".join(row["distinct_candidate_owners"]),
                "|".join(str(x["position"]) for x in row["canonical_decisions"]),
                (row["culturemech_recipe"] or {}).get("display_name", ""),
                compact(row["source_names"]),
            ]
        )
    table_raw = table.getvalue().encode()
    (args.output / "exclusions.tsv").write_bytes(table_raw)
    summary = {
        "mim_revision": MIM,
        "culturemech_revision": CM,
        "input_sha256": {
            "culturemech_membership_unknown_ids.tsv": sha(unknown),
            "ingredient_occurrences.tsv": scope["occurrences_sha256"],
            "native_membership_scope": sha(scope_raw),
            SSSOM: sha(canonical),
            DECISIONS: sha(decisions),
            RECIPE_CATALOG: sha(catalog),
            "complete_native_owner_inventory": CATALOG,
            **producers,
        },
        "evidence_sha256": sha(evidence),
        "exclusions_tsv_sha256": sha(table_raw),
        "source_ids": len(rows),
        "source_id_recipe_pairs": sum(r["distinct_recipes"] for r in rows),
        "distinct_recipes": len(all_recipes),
        "occurrences": sum(r["occurrences"] for r in rows),
        "evidence_lanes": dict(sorted(Counter(r["evidence_lane"] for r in rows).items())),
        "mim_owners_checked": len(owners),
        "canonical_rows_checked": 9620,
        "source_bindings_added": 0,
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
