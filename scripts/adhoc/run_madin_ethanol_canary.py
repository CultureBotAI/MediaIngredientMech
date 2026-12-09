"""Run the unchanged ordinary Madin writer on one complete original parent.

Inputs: prepared, hash-checked source and native KG tree. Outputs: private raw
writer files and an aggregate material-only receipt. No source binding, graph
promotion or organism-level assessment is performed. 2026-12-09.
"""

import contextlib
import json
import os
import sys
from pathlib import Path

from prepare_madin_ethanol_canary import (
    CURIE,
    PRIVATE,
    RAW_PINS,
    ROOT,
    TERM,
    canonical,
    file_sha,
    require,
    sha,
    store,
    table,
)


def main():
    preflight = json.loads((ROOT / "reports/madin_ethanol_canary/preflight.json").read_bytes())
    native = PRIVATE / "native-code"
    output = PRIVATE / "ordinary-canary-output"
    require(not output.exists(), "Refusing to overwrite a previous physical canary")
    require(Path.cwd().resolve() == native.resolve(), "Run from the exact staged native project")
    raw = native / "data/raw"
    source = raw / "one-original-parent.csv"
    require(file_sha(source) == preflight["canary_csv_sha256"], "Canary source differs")
    selected = json.loads((PRIVATE / "selected-original-parent.json").read_bytes())
    require(
        sha(canonical(selected["parent"])) == preflight["original_parent_sha256"],
        "Original parent differs",
    )
    require(
        os.environ.get("KG_MICROBE_METPO_TEMPLATE_DIR") == str(raw),
        "Use exact staged native templates",
    )
    require(sys.path[1] == str(native) or str(native) in sys.path, "Native import path missing")
    for name, expected in RAW_PINS.items():
        if name == "madin_etal.csv":
            continue
        require(file_sha(raw / name) == expected, f"Native input differs: {name}")
    log = PRIVATE / "ordinary-canary-native.log"
    with (
        log.open("x") as stream,
        contextlib.redirect_stdout(stream),
        contextlib.redirect_stderr(stream),
    ):
        from kg_microbe.transform_utils.madin_etal import madin_etal

        require(
            Path(madin_etal.__file__).resolve()
            == native / "kg_microbe/transform_utils/madin_etal/madin_etal.py",
            "Wrong operator imported",
        )
        writer = madin_etal.MadinEtAlTransform(input_dir=str(raw), output_dir=str(output))
        writer.run(data_file="one-original-parent.csv", show_status=False)
    nodes_path = output / "madin_etal/nodes.tsv"
    edges_path = output / "madin_etal/edges.tsv"
    require(
        nodes_path.stat().st_size > 0 and edges_path.stat().st_size > 0, "Writer output missing"
    )
    material_nodes = [
        {key: row[key] for key in ("id", "name", "category")}
        for row in table(nodes_path)
        if row["id"] == CURIE
    ]
    require(
        len(material_nodes) == 1 and material_nodes[0]["name"] == TERM,
        "Selected material node differs",
    )
    private_subject = "NCBITaxon:" + selected["parent"]["tax_id"]
    written = sum(
        row["subject"] == private_subject and row["object"] == CURIE for row in table(edges_path)
    )
    require(
        written == preflight["selected_parent_material_edges_in_frozen_output"] == 1,
        "Selected original field did not survive the ordinary writer",
    )
    for name, expected in RAW_PINS.items():
        if name != "madin_etal.csv":
            require(file_sha(raw / name) == expected, f"Native input changed: {name}")
    require(file_sha(source) == preflight["canary_csv_sha256"], "Writer changed source parent")
    receipt = {
        "status": "ONE_ORIGINAL_PARENT_WRITTEN_AND_READ_BACK",
        "material": TERM,
        "native_endpoint": CURIE,
        "existing_material_candidate": preflight["existing_mim_owner"],
        "kg_revision": preflight["kg_revision"],
        "ordinary_entrypoint": "MadinEtAlTransform.run",
        "selected_complete_parents": 1,
        "selected_original_scalar_fields": 1,
        "complete_parent_sha256": preflight["original_parent_sha256"],
        "selected_written_material_nodes": len(material_nodes),
        "selected_parent_material_edges": written,
        "frozen_output_agrees_on_selected_material_endpoint": True,
        "original_native_identifiers_preserved": True,
        "all_staged_source_inputs_unchanged": True,
        "private_output_sha256": {
            "nodes.tsv": file_sha(nodes_path),
            "edges.tsv": file_sha(edges_path),
        },
        "preflight_sha256": file_sha(ROOT / "reports/madin_ethanol_canary/preflight.json"),
        "accepted_source_bindings": 0,
        "new_release_decisions": 0,
        "scope": "One ethanol scalar in one unchanged complete original parent; raw source and graph files stay private.",
        "limitations": [
            "The material candidate and successful native transport do not approve a source-to-MIM binding.",
            "No broader source cohort, finalization or merged graph was run.",
            "Other parent fields and cached background role rows are outside the material assessment.",
        ],
    }
    store(
        ROOT / "reports/madin_ethanol_canary/canary.json",
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
