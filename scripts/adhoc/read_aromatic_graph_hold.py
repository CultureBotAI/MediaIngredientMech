"""MIM #1999, 2026-12-11. Reopen the historical aromatic graph hold for review intake.

Inputs are the integrated MIM checkout, frozen graph checkout, original November
publication, pinned KG-Microbe ChEBI table and scratch directory. Stdout is a
one-owner comparison. The future December hold payload has to be inspected anew.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from mediaingredientmech.validation import current_semantic_release as graph

MIM = "151e36949c2b0eb2acd2f1b77ed50faf83c5c4b9"
PROJECTION = "4f57a1f3a9ed6b20d2c103c4e7f46d14c6b571f5"
APPLICATION = "e84b0d75bd512ff417c04aa384542f8686ee41f876b40f035004d70a44a1dfbe"
OWNER = "data/ingredients/mapped/Aromatic_Compound.yaml"
MAPPING = "mappings/ingredient_mappings.sssom.tsv"
REVIEW = "reports/successor_sssom_20261208/mapping-review.json"
ONTOLOGIES = "reports/successor_sssom_20261208/kg-microbe-ontology-nodes.sha256"
HOLD = "MIM.hold:724-aromatic-trait-synonym"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def committed(root, path):
    raw = (root / path).read_bytes()
    expected = subprocess.check_output(["git", "-C", root, "show", f"{MIM}:{path}"])
    check(raw == expected, f"Integrated input changed: {path}")
    return raw


def original(path, pin):
    raw = path.read_bytes()
    check(sha(raw) == pin, f"Original application input changed: {path.name}")
    return raw


def inspect(args):
    mim = args.mim.resolve()
    check(Path(graph.__file__).resolve().parents[3] == mim, "Wrong MIM graph reader")
    graph.reviewed_export_route._historical_checkout(mim, MIM)
    owner_raw = committed(mim, OWNER)
    owner = yaml.safe_load(owner_raw)
    app = json.loads(original(args.publication / "application.json", APPLICATION))
    check(app["state"] == "COMPLETE", "November application incomplete")
    pub = json.loads(
        original(
            args.publication / "publication.json",
            app["outputs"]["mappings/stable_sssom_publication.json"],
        )
    )
    applied = args.publication / "applied.sssom.tsv"
    _, _, old_rows = read_sssom(applied, content=original(applied, app["outputs"][MAPPING]))
    source = committed(mim, MAPPING)
    _, _, rows = read_sssom(mim / MAPPING, content=source)
    review = json.loads(committed(mim, REVIEW))
    check(review["source_sha256"] == sha(source), "December review source differs")

    history = graph.historical_proof(args.historical.resolve(), PROJECTION, args.scratch.resolve())
    # Only this live owner is supplied. The native function itself demands every
    # historical hold. A second held owner would fail here instead of disappearing.
    holds = graph.hold_payloads(history, {OWNER: owner}, {OWNER: sha(owner_raw)}, old_rows, pub)
    check([item["hold_id"] for item in holds] == [HOLD], "Historical graph holds differ")
    hold = holds[0]
    negative = hold["original_negative"]
    resolution = hold["historical_obligation"]
    correction_sha = sha(history["before"][resolution["evidence"]])
    check(correction_sha == resolution["evidence_sha256"], "Resolution evidence differs")
    installed = [
        row
        for row in pub["selection"]["rows"]
        if row["owner"] == OWNER and row["proposed_row"] == hold["current_row"]
    ]
    check(len(installed) == 1, "November installation decision missing or duplicated")
    projected = hold["projected_row"]
    positions = [i for i, row in enumerate(rows, 1) if row == projected]
    check(len(positions) == 1, "December source differs from the complete projected row")
    matches = [d for d in review["decisions"] if d["source_position"] == positions[0]]
    check(
        len(matches) == 1 and matches[0]["owner_record"] == OWNER,
        "December decision differs",
    )
    decision = matches[0]
    check(decision["row_sha256"] == row_sha256(projected), "Decision names another row")
    evidence_name = decision["review_evidence"]
    evidence_raw = committed(mim, evidence_name)
    evidence_sha = sha(evidence_raw)
    check(evidence_sha == review["inputs"][evidence_name], "Evidence digest differs")
    evidence = json.loads(evidence_raw)["entries"][decision["evidence_key"]]
    check(
        evidence["owner_record"] == OWNER
        and evidence["owner_record_sha256"] == sha(owner_raw)
        and evidence["row_sha256"] == decision["row_sha256"]
        and evidence["disposition"] == decision["disposition"],
        "Evidence does not bind the current owner, row and decision",
    )
    check(projected["subject_id"] == owner["mim_id"], "Unexpected permanent subject")
    empty_pair = graph._hold_reviews(
        graph.Inputs(mim), {"hold_reviews": {}, "review_inputs": {}}, holds, None
    )

    pins = {
        name: digest
        for digest, name in (
            line.split() for line in committed(mim, ONTOLOGIES).decode().splitlines()
        )
    }
    authority = original(args.chebi, pins["chebi_nodes.tsv"])
    with io.TextIOWrapper(io.BytesIO(authority), encoding="utf-8", newline="") as stream:
        nodes = [
            row
            for row in csv.DictReader(stream, delimiter="\t")
            if row["id"] == projected["object_id"]
        ]
    check(len(nodes) == 1, "ChEBI target is missing or duplicated")
    node = nodes[0]
    aliases = projected["other"].split("|")
    check(
        not node["deprecated"]
        and node["name"] == projected["object_label"]
        and set(aliases) <= set(node["synonym"].split("|")),
        "ChEBI label or synonym mismatch",
    )
    rejected = "degradation: aromatic compound"
    check(
        any(
            s["synonym_text"] == rejected and s["synonym_type"] == "REJECTED_LABEL"
            for s in owner["synonyms"]
        ),
        "Original rejected trait is missing",
    )
    check(
        rejected not in aliases and rejected not in hold["current_row"]["other"].split("|"),
        "Rejected trait exported",
    )
    return {
        "scope": "Historical graph obligation, November installation and installed December ordinary decision",
        "integrated_revision": MIM,
        "historical_projection": PROJECTION,
        "historical_graph_integrity": history["result"]["integrity"],
        "hold_id": HOLD,
        "historical_negative_disposition": negative["disposition"],
        "historical_negative_assertion_sha256": negative["assertion_sha256"],
        "historical_resolution": resolution["resolution"],
        "historical_resolution_evidence": resolution["evidence"],
        "historical_resolution_evidence_sha256": correction_sha,
        "owner": owner["mim_id"],
        "owner_sha256": sha(owner_raw),
        "target": node["id"],
        "november_application_sha256": APPLICATION,
        "november_applied_sha256": app["outputs"][MAPPING],
        "november_installation_entry": installed[0]["entry_id"],
        "november_installation_disposition": installed[0]["disposition"],
        "november_proposed_row_sha256": row_sha256(hold["current_row"]),
        "november_changed_fields_from_projected": sorted(hold["changed_cells"]),
        "december_position": positions[0],
        "december_source_sha256": sha(source),
        "december_review_row_sha256": decision["row_sha256"],
        "december_mapping_decision": decision["disposition"],
        "december_decision_evidence": evidence_name,
        "december_decision_evidence_key": decision["evidence_key"],
        "december_decision_evidence_sha256": evidence_sha,
        "hypothetical_graph_disposition_if_no_review_pair_supplied": empty_pair[HOLD],
        "kgm_chebi_sha256": pins["chebi_nodes.tsv"],
        "chebi_synonyms_used": aliases,
        "rejected_source_spelling": rejected,
        "new_scientific_decisions": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mim", "historical", "publication", "chebi", "scratch"):
        parser.add_argument("--" + name, type=Path, required=True)
    print(json.dumps(inspect(parser.parse_args()), sort_keys=True, indent=2))
