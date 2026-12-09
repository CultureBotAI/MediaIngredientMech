"""Rank original nested MediaDive references against the paired MIM release (#1832, KG #2069, 2026-12-09).

Inputs are the pinned KG census, native nested audit, provider originals, MIM
companion, and its original Git records. Outputs are aggregate and identifier-only
tables. A lexical match never confers a source identity or mixture equivalence.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import tarfile
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import yaml
from inspect_unlisted_mediadive_target_names import PINS as PAIR
from prioritize_withheld_mediadive_endpoints import capture, mapping_rows

from mediaingredientmech.identity_projection import revision_files

ROOT = Path(__file__).resolve().parents[2]
PINS = {
    "census": "0c3960c01fb0cc2559c7dfdd21461b58ac37f51ff01b886626cced8e92b9fc47",
    "audit": "e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847",
    "catalogue": "454a3d3b5061bd2347f9520dafe2746a50e830611cb8753eb7e8ea4f9bde12f0",
    "media_detailed": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    "solutions": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "companion": PAIR["companion"],
    "sssom": PAIR["sssom"],
}
MATERIAL = {"STOCK_SOLUTION", "UNDEFINED_MIXTURE"}
CHILD_FIELDS = (
    "source_id",
    "positions",
    "definition_status",
    "reference_label_count",
    "typed_candidate_owners",
    "structured_provider_evidence_owners",
    "definition_name_owners",
    "reference_name_owners",
    "eligible_mixture_type_owners",
    "named_medium_owners",
    "other_type_owners",
    "excluded_registry_owners",
    "distinct_candidate_owners",
    "reviewed_bindings",
)
CANDIDATE_FIELDS = (
    "source_id",
    "positions",
    "mim_id",
    "ingredient_type",
    "type_scope",
    "registry_status",
    "mapping_status",
    "owner_sha256",
    "owner_supported_sssom_rows",
    "owner_withheld_sssom_rows",
    "typed_matches",
    "structured_provider_evidence",
    "exact_definition_name",
    "exact_reference_name_positions",
)


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def provider_uri(value):
    """Recognize complete provider record URLs, excluding prose, queries and other input kinds."""
    if not isinstance(value, str) or not value.startswith(("https://", "http://")):
        return None
    parts = urlsplit(value)
    path = re.fullmatch(
        r"/(?:(?:rest/solution|solutions?)/([1-9][0-9]*)|download/solution/([1-9][0-9]*)(?:/pdf)?)/?",
        parts.path,
    )
    if parts.netloc.lower() != "mediadive.dsmz.de" or parts.query or parts.fragment or not path:
        return None
    return "mediadive.solution:" + (path[1] or path[2])


def provider_inputs(census, ledger, raw_dir):
    scope = json.loads(capture(census, "census", PINS))["mediadive_nested_solutions"]
    catalogue, media, solutions = (
        json.loads(capture(raw_dir / (name + ".json"), name, PINS))
        for name in ("catalogue", "media_detailed", "solutions")
    )
    parents = set()
    for entry in catalogue["data"]:
        for embedded in media[str(entry["id"])].get("solutions", []):
            parent = str(embedded["id"])
            if "recipe" in embedded or "steps" in embedded:
                require(embedded == solutions[parent], "Embedded and standalone parent differ")
            parents.add(parent)
    occurrences = {}
    for parent in parents:
        for pos, row in enumerate(solutions[parent].get("recipe") or [], 1):
            child = row.get("solution_id")
            if child is not None:
                require(
                    row.get("compound_id") is None, "Compound and solution share a source position"
                )
                locator = f"mediadive.solution:{parent}#recipe/{pos}"
                occurrences[locator] = (f"mediadive.solution:{child}", row)
    counts = Counter()
    labels = defaultdict(Counter)
    audit = csv.DictReader(
        io.StringIO(capture(ledger, "audit", PINS).decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    )
    for item in audit:
        locator = item["source_assertion_id"]
        require(locator in occurrences, "Unexpected or duplicate nested location")
        key, row = occurrences.pop(locator)
        child = str(row["solution_id"])
        require(
            item["retained_identifier"] == key
            and item["disposition"] == "native_reference_retained"
            and item["source_input_sha256"] == PINS["solutions"]
            and encoded(row) == item["source_record"].encode()
            and sha(encoded(row)) == item["source_record_sha256"]
            and item["child_status"] == ("present" if child in solutions else "missing"),
            "Original source and nested identity audit differ",
        )
        if child in solutions:
            require(str(solutions[child]["id"]) == child, "Wrong standalone child ID")
        counts[key] += 1
        label = row.get("solution")
        if isinstance(label, str) and label:
            labels[key][label] += 1
    absent = sorted(k for k in counts if k.split(":")[1] not in solutions)
    require(
        not occurrences
        and counts == scope["occurrences_by_source_solution"]
        and len(parents) == 5442
        and len(counts) == scope["source_solution_ids"] == 1960
        and sum(counts.values()) == scope["occurrences"] == 4821
        and absent == sorted(scope["missing_child_ids"])
        and len(absent) == 3
        and scope["reviewed_whole_material_occurrences"] == 0,
        "Incomplete nested ingredient census",
    )
    return counts, labels, {k: v.get("name", "") for k, v in solutions.items()}


def identity_inputs(companion, keys, repo):
    with tarfile.open(
        fileobj=io.BytesIO(capture(companion, "companion", PINS)), mode="r:gz"
    ) as package:
        meta = json.load(package.extractfile("manifest.json"))
        identities = mapping_rows(package, "registered-identities.tsv")
        node_rows = mapping_rows(package, "mim_nodes.tsv")
        sssom = package.extractfile("mim-reviewed-sssom.tar.gz").read()
    require(
        sha(sssom) == meta["sssom_package_sha256"] == PINS["sssom"], "Wrong paired mapping release"
    )
    registry = {e["mim_id"]: e for e in identities}
    nodes = {n["id"]: n for n in node_rows}
    require(
        len(identities) == len(registry) == 9980
        and len(nodes) == len(node_rows) == 9896
        and set(nodes) == {m for m, e in registry.items() if e["ingredient_node"] == "true"},
        "Incomplete paired identity inventory",
    )
    typed = defaultdict(lambda: defaultdict(set))
    citations = defaultdict(lambda: defaultdict(set))
    names = defaultdict(set)

    def match(value, owner, role):
        value = provider_uri(value) or value
        if isinstance(value, str) and value in keys:
            require(owner in registry, "Identifier refers to an unregistered owner")
            typed[value][owner].add(role)

    with tarfile.open(fileobj=io.BytesIO(sssom), mode="r:gz") as package:
        decisions = mapping_rows(package, "mapping-dispositions.tsv")
        partitions = {
            "SUPPORTED": iter(mapping_rows(package, "ingredient_mappings.sssom.tsv")),
            "WITHHOLD": iter(mapping_rows(package, "withheld_mappings.sssom.tsv")),
        }
        for pos, vote in enumerate(decisions, 1):
            row = next(partitions[vote["disposition"]])
            require(
                int(vote["source_position"]) == pos and sha(encoded(row)) == vote["row_sha256"],
                "Mapping evidence differs from its physical partition",
            )
            match(
                row["object_id"],
                row["subject_id"],
                f"SSSOM/{vote['disposition']}/{row['predicate_id']}/{pos}",
            )
        require(
            len(decisions) == 9620
            and all(next(rows, None) is None for rows in partitions.values()),
            "Incomplete SSSOM partitions",
        )
        for entry in mapping_rows(package, "subject-id-migration.tsv"):
            match(entry["old_subject_id"], entry["new_subject_id"], "old_subject_id")
    filenames = {
        "registry": "data/ids/mim_id_registry.tsv",
        "lifecycle": "data/ids/mim_id_lifecycle.tsv",
    }
    paths = [e["source_record"] for e in identities if e["source_record"]]
    blobs = revision_files(repo, meta["source_revision"], [*paths, *filenames.values()])
    for role, name in filenames.items():
        require(sha(blobs[name]) == meta[role + "_sha256"], "Wrong original identity ledger")
    for owner, entry in registry.items():
        match(owner, owner, "registered_id")
        match(entry["resolver_uri"], owner, "resolver_uri")
        if not entry["source_record"]:
            continue
        body = blobs[entry["source_record"]]
        require(sha(body) == entry["owner_sha256"], "Registered owner digest differs")
        record = yaml.load(body, Loader=yaml.CSafeLoader)
        kind = record.get("ingredient_type") or ""
        require(
            record["mim_id"] == owner
            and kind == entry["ingredient_type"]
            and record["mapping_status"] == entry["mapping_status"],
            "Owner declaration differs",
        )
        name = record["preferred_term"]
        if owner in nodes:
            node = nodes[owner]
            require(
                (node["name"], node["ingredient_type"], node["source_record"])
                == (name, kind, entry["source_record"]),
                "Projected preferred name differs",
            )
        if name:
            names[name].add(owner)
        match(record.get("identifier"), owner, "owner_identifier")
        match((record.get("ontology_mapping") or {}).get("ontology_id"), owner, "owner_ontology_id")
        for identifier in record.get("legacy_identifiers") or []:
            match(identifier, owner, "owner_legacy_identifier")
        for field in ("ontology_mapping", "component_assertion"):
            for evidence in (record.get(field) or {}).get("evidence") or []:
                url = evidence.get("source")
                key = provider_uri(url)
                if key in keys:
                    citations[key][owner].add(f"{field}.evidence/{evidence['evidence_type']}/{url}")
    return registry, typed, citations, names, meta["source_revision"]


def type_scope(entry):
    if entry["ingredient_node"] != "true":
        return "excluded_registry_record"
    if entry["ingredient_type"] in MATERIAL:
        return "registered_mixture_type"
    if entry["ingredient_type"] == "NAMED_MEDIUM":
        return "named_medium_for_separate_review"
    return "other_or_unspecified_type"


def review(args):
    counts, ref_labels, definitions = provider_inputs(args.census, args.audit, args.raw)
    subset = [args.source_id] if args.source_id else sorted(counts, key=lambda k: (-counts[k], k))
    require(all(k in counts for k in subset), "Requested child outside the native population")
    registry, typed, citations, names, source_revision = identity_inputs(
        args.companion, set(subset), args.repository
    )
    ids, candidates = [], []
    for key in subset:
        child = key.split(":")[1]
        definition = definitions.get(child)
        def_owners = names.get(definition, set())
        ref_owners = Counter()
        for label, n in ref_labels[key].items():
            for owner in names.get(label, set()):
                ref_owners[owner] += n
        union = def_owners | set(ref_owners) | set(typed[key]) | set(citations[key])
        kinds = Counter()
        for owner in sorted(union):
            declaration = registry[owner]
            kind = type_scope(declaration)
            kinds[kind] += 1
            candidates.append(
                {
                    "source_id": key,
                    "positions": counts[key],
                    "mim_id": owner,
                    "ingredient_type": declaration["ingredient_type"],
                    "type_scope": kind,
                    "registry_status": declaration["registry_status"],
                    "mapping_status": declaration["mapping_status"],
                    "owner_sha256": declaration["owner_sha256"],
                    "owner_supported_sssom_rows": declaration["supported_sssom_rows"],
                    "owner_withheld_sssom_rows": declaration["withheld_sssom_rows"],
                    "typed_matches": "|".join(sorted(typed[key].get(owner, ()))),
                    "structured_provider_evidence": "|".join(sorted(citations[key].get(owner, ()))),
                    "exact_definition_name": owner in def_owners,
                    "exact_reference_name_positions": ref_owners[owner],
                }
            )
        ids.append(
            {
                "source_id": key,
                "positions": counts[key],
                "definition_status": "present" if child in definitions else "missing",
                "reference_label_count": len(ref_labels[key]),
                "typed_candidate_owners": len(typed[key]),
                "structured_provider_evidence_owners": len(citations[key]),
                "definition_name_owners": len(def_owners),
                "reference_name_owners": len(ref_owners),
                "eligible_mixture_type_owners": kinds["registered_mixture_type"],
                "named_medium_owners": kinds["named_medium_for_separate_review"],
                "other_type_owners": kinds["other_or_unspecified_type"],
                "excluded_registry_owners": kinds["excluded_registry_record"],
                "distinct_candidate_owners": len(union),
                "reviewed_bindings": 0,
            }
        )
    groups = {
        "typed_identifier": lambda r: r["typed_candidate_owners"] > 0,
        "structured_provider_evidence": lambda r: r["structured_provider_evidence_owners"] > 0,
        "exact_definition_label": lambda r: r["definition_name_owners"] > 0,
        "exact_reference_label": lambda r: r["reference_name_owners"] > 0,
        "any_candidate": lambda r: r["distinct_candidate_owners"] > 0,
        "competing_owners": lambda r: r["distinct_candidate_owners"] > 1,
        "registered_mixture_type_lead": lambda r: r["eligible_mixture_type_owners"] > 0,
        "no_candidate": lambda r: not r["distinct_candidate_owners"],
        "missing_definition": lambda r: r["definition_status"] == "missing",
    }
    owner_frequency = Counter(row["mim_id"] for row in candidates)
    shared_children = {row["source_id"] for row in candidates if owner_frequency[row["mim_id"]] > 1}
    summary = {
        "inputs_sha256": PINS,
        "registered_owner_source_revision": source_revision,
        "selected_child_ids": len(ids),
        "selected_positions": sum(r["positions"] for r in ids),
        "candidate_pairs": len(candidates),
        "distinct_candidate_owners": len(owner_frequency),
        "owners_proposed_for_multiple_selected_children": sum(
            n > 1 for n in owner_frequency.values()
        ),
        "children_with_a_shared_candidate_owner": len(shared_children),
        "positions_with_a_shared_candidate_owner": sum(counts[key] for key in shared_children),
        "reviewed_whole_material_bindings": 0,
        "overlapping_groups": {
            key: {
                "child_ids": sum(test(r) for r in ids),
                "positions": sum(r["positions"] for r in ids if test(r)),
            }
            for key, test in groups.items()
        },
    }
    return summary, ids, candidates


def tsv(fields, rows):
    target = io.StringIO(newline="")
    writer = csv.DictWriter(target, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return target.getvalue().encode()


def save(directory, summary, ids, candidates):
    files = {
        "child-ids.tsv": tsv(CHILD_FIELDS, ids),
        "owner-candidates.tsv": tsv(CANDIDATE_FIELDS, candidates),
    }
    summary["table_sha256"] = {name: sha(raw) for name, raw in files.items()}
    files["summary.json"] = (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode()
    with tempfile.TemporaryDirectory(dir=directory.parent) as temporary:
        staged = Path(temporary) / "ready"
        staged.mkdir()
        for name, raw in files.items():
            (staged / name).write_bytes(raw)
            require((staged / name).read_bytes() == raw, "Staged evidence differs")
        directory.mkdir()  # Reserve a fresh destination. Existing files and directories are immutable.
        os.replace(staged, directory)
    return {name: sha(raw) for name, raw in files.items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("census", "audit", "raw", "companion", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument(
        "--source-id", help="Limit classification to one complete mediadive.solution identifier"
    )
    args = parser.parse_args()
    print(json.dumps(save(args.output, *review(args)), sort_keys=True))
