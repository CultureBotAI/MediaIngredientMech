"""Inspect the source-defined stock 4178 for the independent 2026-12-09 MIM review.

Read the two frozen provider exports, both native KG audits, the paired MIM
release and the maintained owner. Emit hashed coordinates and aggregate
comparisons. No formulation data or source binding is written.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OWNER_PATH = "data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml"
OWNER_ID = "MIM:0002523"
STOCK = "mediadive.solution:4178"
URL = "https://mediadive.dsmz.de/download/solution/4178/pdf"
HOMONYMS = [595, 2243, 2996, 3527, 4178]
PINS = {
    "solutions": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "embedded": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    "original_audit": "e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847",
    "v6_audit": "1d876a4398c531a08a0bcc28422c13efbcf8096cd787da4dcb7ae417da71ed5b",
    "owner": "f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62",
    "curated": "c440675ed940726240b94ea04e0563e6496bbff33da7023fd620b3e623276d9a",
    "companion": "a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c",
    "sssom": "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9",
}
CURATION = "84881aa1f4073f0fd4cff7ee80bf504fd5042e22"
RELEASE = "783620bbf7b891aca8e849891b40f255c98f6e98"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pinned(data, role):
    require(sha(data) == PINS[role], "Different " + role)
    return data


def encoded(row):
    return json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def tsv(data):
    return csv.DictReader(io.StringIO(data.decode()), delimiter="\t", quoting=csv.QUOTE_NONE)


def citations(owner):
    assertion = owner["component_assertion"]
    require(
        assertion["method"] == "RECIPE_TRANSCRIPTION" and assertion["completeness"] == "COMPLETE",
        "Unconfirmed whole-material source",
    )
    cited = [
        e
        for e in assertion["evidence"]
        if e.get("evidence_type") == "RECIPE_SOURCE"
        and e.get("source") == URL
        and "4178" in e["source_record"]
    ]
    require(len(cited) == 1, "Different structured provider declaration")


def owner_evidence(companion):
    raw = pinned((ROOT / OWNER_PATH).read_bytes(), "owner")
    for rev, role in ((CURATION, "curated"), (RELEASE, "owner")):
        blob = subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(ROOT), "show", f"{rev}:{OWNER_PATH}"]
        )
        citations(yaml.safe_load(pinned(blob, role)))
    owner = yaml.safe_load(raw)
    require(
        owner["mim_id"] == OWNER_ID and owner["ingredient_type"] == "STOCK_SOLUTION",
        "Different registered stock",
    )
    with tarfile.open(
        fileobj=io.BytesIO(pinned(companion.read_bytes(), "companion")), mode="r:gz"
    ) as package:
        (registered,) = [
            r
            for r in tsv(package.extractfile("registered-identities.tsv").read())
            if r["mim_id"] == OWNER_ID
        ]
        external = pinned(package.extractfile("mim-reviewed-sssom.tar.gz").read(), "sssom")
    require(
        registered["registry_status"] == "active"
        and not registered["replaced_by"]
        and registered["ingredient_node"] == "true"
        and registered["source_record"] == OWNER_PATH
        and registered["owner_sha256"] == PINS["owner"]
        and registered["ingredient_type"] == "STOCK_SOLUTION"
        and registered["supported_sssom_rows"] == registered["withheld_sssom_rows"] == "1",
        "Different paired registry status",
    )
    with tarfile.open(fileobj=io.BytesIO(external), mode="r:gz") as archive:
        decisions = [
            {
                k: r[k]
                for k in (
                    "source_position",
                    "row_sha256",
                    "predicate_id",
                    "object_id",
                    "disposition",
                )
            }
            for r in tsv(archive.extractfile("mapping-dispositions.tsv").read())
            if r["subject_id"] == OWNER_ID
        ]
    expected = [
        ("2826", "017b1b545de5f9520de357d2d0a51138395a95d2bf874b41c58fc4744c136a42", "WITHHOLD"),
        ("2827", "472f18436b319321c8d0e73ccf4a294e7610d86725e19cf8f5d41b3566784fac", "SUPPORTED"),
    ]
    require(
        [(r["source_position"], r["row_sha256"], r["disposition"]) for r in decisions] == expected,
        "Different external decisions",
    )
    return owner, decisions


def occurrences(parents, number):
    positions = {}
    mentions = 0
    for parent in parents:
        for number_in_parent, row in enumerate(parent.get("recipe") or [], 1):
            if row.get("solution_id") != number:
                continue
            locator = f"mediadive.solution:{parent['id']}#recipe/{number_in_parent}"
            original = encoded(row)
            require(
                positions.setdefault(locator, original) == original,
                "Inconsistent repeated original position",
            )
            mentions += 1
    return positions, mentions


def verify_audit(role, path, positions, chosen):
    records = [r for r in tsv(pinned(path.read_bytes(), role)) if r["retained_identifier"] == STOCK]
    entries = {r["source_assertion_id"]: r for r in records}
    require(
        len(entries) == len(records) == 21 and entries.keys() == positions.keys(),
        "Different original cohort in " + role,
    )
    for locator in chosen:
        r = entries[locator]
        require(
            r["source_record"].encode() == positions[locator]
            and r["source_record_sha256"] == sha(positions[locator])
            and r["source_input_sha256"] == PINS["solutions"]
            and r["disposition"] == "native_reference_retained"
            and r["child_status"] == "present",
            "Unauthenticated original row in " + role,
        )


def check(args):
    owner, decisions = owner_evidence(args.companion)
    definitions = json.loads(pinned(args.solutions.read_bytes(), "solutions"))
    detail = json.loads(pinned(args.embedded.read_bytes(), "embedded"))
    stock, alternate = definitions["4178"], definitions["595"]
    same_name = sorted(v["id"] for v in definitions.values() if v["name"] == stock["name"])
    require(
        stock["id"] == 4178
        and same_name == HOMONYMS
        and stock["name"].casefold() == owner["preferred_term"].casefold(),
        "Different provider identity or homonym cohort",
    )
    original, count = occurrences(definitions.values(), 4178)
    parents = [s for m in detail.values() for s in m.get("solutions", [])]
    second, mentions = occurrences(parents, 4178)
    child_copies = [p for p in parents if p["id"] == 4178 and "recipe" in p]
    require(
        count == len(original) == 21
        and second.keys() == original.keys()
        and len(child_copies) == 21
        and all(s == stock for s in child_copies),
        "Different provider stock or coordinates",
    )
    chosen = sorted(original)[:1] if args.first else sorted(original)
    for key in chosen:
        r = json.loads(original[key])
        require(
            r["solution"] == stock["name"]
            and r.get("compound_id") is None
            and second[key] == original[key],
            "Different original typed child role",
        )
    for role in ("original_audit", "v6_audit"):
        verify_audit(role, getattr(args, role), original, chosen)
    fields = set().union(*(r.keys() for r in stock["recipe"] + alternate["recipe"]))
    require(
        len(stock["recipe"]) == len(alternate["recipe"]) == 10,
        "Different alternate material population",
    )
    differing = sorted(
        k
        for k in fields
        if any(
            a.get(k) != b.get(k) for a, b in zip(stock["recipe"], alternate["recipe"], strict=True)
        )
    )
    require(
        differing == ["attribute"] and stock["steps"] != alternate["steps"],
        "Alternative material definition changed",
    )
    return {
        "provider": STOCK,
        "owner": OWNER_ID,
        "original_sha256": PINS,
        "same_name_ids": same_name,
        "whole_material_owner_citation": URL,
        "original_reference_population": count,
        "embedded_mentions": mentions,
        "complete_embedded_copies": len(child_copies),
        "verified_positions": len(chosen),
        "distinct_parents": len({k.split("#")[0] for k in chosen}),
        "coordinate_and_record_sha256": [[sha(k.encode()), sha(original[k])] for k in chosen],
        "source_595_comparison": {
            "same_typed_constituents_in_order": True,
            "different_provider_attribute": True,
            "identical_complete_source_definition": False,
            "selected_occurrences": 0,
        },
        "unchanged_owner_mapping_decisions": decisions,
        "source_bindings_added": 0,
        "release_decisions_added": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("solutions", "embedded", "original_audit", "v6_audit", "companion"):
        parser.add_argument(key, type=Path)
    parser.add_argument("--first", action="store_true")
    print(json.dumps(check(parser.parse_args()), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
