"""Check the two original provider views and the native registry for the stock 241 identity review, 2026-12-09.

Read the frozen bulk directory, coordinate audit and paired MIM companion. Emit only identifier
metadata, counts and content digests. Use --first for the original one-coordinate canary.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "mediadive.solution:241"
MIM = "MIM:0002999"
URI = "https://mediadive.dsmz.de/rest/solution/241"
OWNER = "data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml"
CANDIDATES = "reports/successor_sssom_20261208/withheld-graph-priorities/nested-solutions/owner-candidates.tsv"
PINS = {
    "solutions": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "media_detailed": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    "audit": "e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847",
    "companion": "a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c",
    "owner": "fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b",
    "candidates": "b8d1c705829f69aba249d171a77d699235fc0f40f7f626586404086deaf556ef",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def capture(path, role):
    body = path.read_bytes()
    require(sha(body) == PINS[role], "Different " + role)
    return body


def table(body):
    return csv.DictReader(io.StringIO(body.decode()), delimiter="\t", quoting=csv.QUOTE_NONE)


def references(parents):
    for parent in parents:
        for position, row in enumerate(parent.get("recipe") or (), 1):
            if row.get("solution_id") == 241:
                yield f"mediadive.solution:{parent['id']}#recipe/{position}", row


def check(args):
    definitions = json.loads(capture(args.raw / "solutions.json", "solutions"))
    media = json.loads(capture(args.raw / "media_detailed.json", "media_detailed"))
    child = definitions["241"]
    require(child["id"] == 241, "Wrong child identity")
    embedded = [parent for medium in media.values() for parent in medium.get("solutions", [])]
    copies = [p for p in embedded if p["id"] == 241 and "recipe" in p]
    require(copies and all(p == child for p in copies), "Embedded child definition differs")
    originals = list(references(definitions.values()))
    rows = dict(originals)
    require(len(rows) == len(originals) == 170, "Changed source coordinate denominator")
    selected = sorted(rows)[:1] if args.first else sorted(rows)
    repeats = defaultdict(list)
    for locator, row in references(embedded):
        repeats[locator].append(row)
    audits = [r for r in table(capture(args.audit, "audit")) if r["retained_identifier"] == SOURCE]
    audited = {r["source_assertion_id"]: r for r in audits}
    require(rows.keys() == repeats.keys() == audited.keys() and len(audits) == len(rows), "Coordinate roster differs")
    commitments = []
    qualifiers = Counter()
    for locator in selected:
        row, native = rows[locator], audited[locator]
        row_sha = sha(canonical(row))
        require(all(r == row for r in repeats[locator]), "Changed embedded occurrence")
        require(row.get("compound_id") is None and row["solution"] == child["name"], "Conflicting reference identity")
        require(native["source_input_sha256"] == PINS["solutions"] and native["disposition"] == "native_reference_retained"
                and native["source_record"].encode() == canonical(row) and native["source_record_sha256"] == row_sha,
                "Native audit differs at selected source position")
        commitments.append([sha(locator.encode()), row_sha])
        for key, value in row.items():
            if value is not None and value != "":
                qualifiers[key] += 1
    owner = yaml.safe_load(capture(ROOT / OWNER, "owner"))
    require(owner["mim_id"] == MIM and owner["ingredient_type"] == "STOCK_SOLUTION", "Wrong permanent owner")
    require(any(e["source"] == URI and e["evidence_type"] == "RECIPE_SOURCE"
                for e in owner["component_assertion"]["evidence"]), "Missing original source citation")
    rejected = [s["synonym_text"] for s in owner["synonyms"] if s["synonym_type"] == "REJECTED_LABEL"]
    require(child["name"] in rejected, "Provider label no longer covered by the owner's lexical restriction")
    with tarfile.open(fileobj=io.BytesIO(capture(args.companion, "companion")), mode="r:gz") as archive:
        declarations = [r for r in table(archive.extractfile("registered-identities.tsv").read()) if r["mim_id"] == MIM]
    require(len(declarations) == 1, "No unique registered owner")
    declaration = declarations[0]
    expected = {"source_record": OWNER, "owner_sha256": PINS["owner"], "registry_status": "active",
                "ingredient_node": "true", "ingredient_type": "STOCK_SOLUTION", "mapping_status": "MAPPED",
                "supported_sssom_rows": "0", "withheld_sssom_rows": "0"}
    require(all(declaration[key] == value for key, value in expected.items()), "Different registered declaration")
    candidates = [r for r in table(capture(ROOT / CANDIDATES, "candidates")) if r["source_id"] == SOURCE]
    structured = [r["mim_id"] for r in candidates if "component_assertion.evidence/RECIPE_SOURCE/" + URI
                  in r["structured_provider_evidence"].split("|")]
    require(structured == [MIM], "Competing structured provider citation")
    return {"source_id": SOURCE, "mim_id": MIM, "selected": len(selected), "denominator": len(rows),
            "distinct_parents": len({loc.split("#")[0] for loc in selected}),
            "embedded_occurrences": sum(len(repeats[loc]) for loc in selected), "embedded_definitions": len(copies),
            "same_name_provider_ids": sorted(p["id"] for p in definitions.values() if p["name"] == child["name"]),
            "populated_source_fields": dict(qualifiers), "original_definition_sha256": sha(canonical(child)),
            "coordinate_records_sha256": sha(canonical(commitments)),
            "first_coordinate_and_record_sha256": commitments[0], "structured_source_owners": structured,
            "retained_generic_label_status": "REJECTED_LABEL", "source_files_sha256": PINS, "build_admissions": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "audit", "companion", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--first", action="store_true")
    args = parser.parse_args()
    payload = (json.dumps(check(args), sort_keys=True, indent=2) + "\n").encode()
    with args.output.open("xb") as stream:
        stream.write(payload)
    require(args.output.read_bytes() == payload, "Persisted source review differs")
    print(sha(payload))
