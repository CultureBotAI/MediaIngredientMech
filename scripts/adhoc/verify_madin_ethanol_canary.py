"""Read back the one-material Madin canary and publish aggregate verification.

Inputs: retained private source/output files, frozen inventory and receipts.
Output: material-only verification.json; no writer rerun or source changes.
Serves the Madin ethanol canary evidence PR. 2026-12-09.
"""

import argparse
import csv
import io
import json
import sys
import tarfile
from collections import Counter

from prepare_madin_ethanol_canary import (
    CURIE,
    PRIVATE,
    RAW_PINS,
    ROOT,
    canonical,
    file_sha,
    require,
    sha,
    store,
    table,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory-root", required=True, type=type(ROOT))
    args = parser.parse_args()
    reports = ROOT / "reports/madin_ethanol_canary"
    preflight = json.loads((reports / "preflight.json").read_bytes())
    canary = json.loads((reports / "canary.json").read_bytes())
    require(file_sha(reports / "preflight.json") == canary["preflight_sha256"], "Preflight differs")
    native = PRIVATE / "native-code"
    archive = PRIVATE / "kg-f10fb390-madin.tar"
    require(file_sha(archive) == preflight["kg_archive_sha256"], "Native archive differs")
    members = 0
    with tarfile.open(archive) as bundle:
        for member in bundle:
            if member.isfile():
                require(
                    sha(bundle.extractfile(member).read()) == file_sha(native / member.name),
                    "Staged native tree differs from archived Git tree",
                )
                members += 1
    require(members > 0, "No native files verified")
    for name, expected in RAW_PINS.items():
        if name != "madin_etal.csv":
            require(
                file_sha(native / "data/raw" / name) == expected, "Staged original input changed"
            )
    selected = json.loads((PRIVATE / "selected-original-parent.json").read_bytes())
    parent = selected["parent"]
    require(sha(canonical(parent)) == canary["complete_parent_sha256"], "Original parent differs")
    source = native / "data/raw/one-original-parent.csv"
    require(file_sha(source) == preflight["canary_csv_sha256"], "Reserialized parent differs")
    require(
        list(csv.DictReader(io.StringIO(source.read_text()))) == [parent], "Full parent changed"
    )
    require(
        "ethanol" in [value.strip() for value in parent["carbon_substrates"].split(",")],
        "Exact original material scalar absent",
    )
    outputs = PRIVATE / "ordinary-canary-output/madin_etal"
    for name, expected in canary["private_output_sha256"].items():
        require(file_sha(outputs / name) == expected, "Original writer output changed")
    require(
        sum(row["id"] == CURIE and row["name"] == "ethanol" for row in table(outputs / "nodes.tsv"))
        == 1,
        "Selected material node changed",
    )
    require(
        sum(
            row["object"] == CURIE and row["subject"] == "NCBITaxon:" + parent["tax_id"]
            for row in table(outputs / "edges.tsv")
        )
        == 1,
        "Selected material endpoint changed",
    )
    owner = canary["existing_material_candidate"]
    require(file_sha(ROOT / owner["path"]) == owner["sha256"], "Existing owner changed")
    mirror = PRIVATE / "retained-m5/b58befb99b46"
    acquisition = [
        json.loads((mirror / (mode + "-receipt.json")).read_bytes()) for mode in ("canary", "full")
    ]
    retained = []
    for receipt in acquisition:
        require(receipt["all_verified"] and receipt["remote_writes"] == 0, "Acquisition differs")
        for item in receipt["files"]:
            require(
                file_sha(mirror / item["path"]) == item["sha256"] == item["expected_sha256"],
                "Retained M5 file changed",
            )
            retained.append(item)
    inventory = args.inventory_root / "source-inputs/other-sources.json"
    status = (
        args.inventory_root / "all-source-status-1aadd0e6-with-empirical/material-source-status.tsv"
    )
    require(
        file_sha(inventory)
        == acquisition[0]["inventory_sha256"]
        == acquisition[1]["inventory_sha256"],
        "Frozen inventory changed",
    )
    require(
        file_sha(status) == "762a3c63e0ae63340265da0c0736b14caf10ef8750a1f73c9b9bb2345ede30f4",
        "Frozen status changed",
    )
    producer = [row for row in table(status) if row["producer"] == "Madin et al."]
    scopes = dict(Counter(row["material_scope"] for row in producer))
    decisions = dict(Counter(row["build_source_decision"] for row in producer))
    require(
        scopes == {"source_typed_substrate": 113, "original_source_spelling": 103},
        "Frozen producer scope differs",
    )
    require(decisions == {"open": 216}, "Frozen source decisions differ")
    require(
        canary["accepted_source_bindings"] == canary["new_release_decisions"] == 0,
        "Canary must not grant source authority",
    )
    receipt = {
        "status": "READBACK_VERIFIED",
        "verified_native_git_files": members,
        "native_git_revision": preflight["kg_revision"],
        "runtime_python": sys.version.split()[0],
        "preflight_sha256": file_sha(reports / "preflight.json"),
        "canary_sha256": file_sha(reports / "canary.json"),
        "frozen_status_sha256": file_sha(status),
        "frozen_source_inventory_sha256": file_sha(inventory),
        "retained_m5_files": retained,
        "retained_m5_acquisition_receipt_sha256": {
            mode: file_sha(mirror / (mode + "-receipt.json")) for mode in ("canary", "full")
        },
        "frozen_madin_source_views_by_scope": scopes,
        "frozen_madin_source_decisions": decisions,
        "selected_original_scalar_fields": 1,
        "selected_material_endpoint": CURIE,
        "existing_material_candidate": owner["mim_id"],
        "accepted_source_bindings": 0,
        "new_release_decisions": 0,
        "production_authorized": False,
        "scope": "One material identity and transport canary; no organism or culture-condition assessment.",
    }
    store(
        reports / "verification.json",
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
    )
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
