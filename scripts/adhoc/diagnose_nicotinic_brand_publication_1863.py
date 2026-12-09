"""Select the actual brand-corrected Claw row against canonical history, MIM #1863, 2026-12-09.

The one-owner Claw output and corrected owner are diagnostic inputs. The earlier
whole scoped generation supplies the registry and immutable pre-correction controls.
"""

import argparse
import csv
import io
import json
import subprocess
import types
from pathlib import Path

from diagnose_nicotinic_publication_selector_1863 import (
    LOADER,
    OBJECT,
    OLD,
    OWNER,
    OWNER_SHA,
    REV,
    SUBJECT,
    SelectedBytes,
    blob,
    checked,
    require,
    row_digest,
    sha,
    subject_view,
)

RECEIPT = "be9fd634fb46a8c2246b9dcde8b0722f1d183b7c748453ab45d834aa5eb8afd0"
ORIGINAL_DISPOSITIONS = "0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61"


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in (
        "source",
        "projection",
        "corrected-owner",
        "baseline",
        "canonical",
        "dispositions",
        "output",
    ):
        cli.add_argument("--" + name, type=Path, required=True)
    args = cli.parse_args()
    root = args.source.resolve()
    require(
        subprocess.check_output(["git", "-C", str(root), "rev-parse", "HEAD"]).decode().strip()
        == REV,
        "Selector revision differs",
    )
    loader = blob(root, LOADER)
    require(loader == (root / LOADER).read_bytes(), "Native loader differs from Git")
    module = types.ModuleType("_authenticated_nicotinic_selector")
    module.__file__ = str(root / LOADER)
    exec(compile(loader, module.__file__, "exec"), module.__dict__)
    capture, op = module.load(root, loader)
    require(capture.git["state"] == "git_commit", "Native selector closure differs")
    api = op.native()
    receipt = json.loads(checked(args.projection / "receipt.json", RECEIPT))
    require(
        receipt["owner"] == SUBJECT and receipt["before_owner_sha256"] == OWNER_SHA, "Wrong owner"
    )
    manifest = json.loads(
        checked(args.baseline / "candidate.sssom.tsv.manifest.json", receipt["generation_sha256"])
    )
    require(manifest.get("cas_dispositions") is None, "Scoped CAS controls changed")
    archived = checked(args.baseline / "candidate.sssom.tsv", receipt["archived_table_sha256"])
    by_path = {Path(item["path"]): item["sha256"] for item in manifest["source_inputs"]}
    paths = [Path(p) for p, subject in manifest["owner_subjects"].items() if subject == SUBJECT]
    require(
        len(paths) == 1 and len(manifest["owner_subjects"]) == 2144, "Wrong baseline owner roster"
    )
    mim = paths[0].parents[3]
    require(mim / OWNER == paths[0] and by_path[paths[0]] == OWNER_SHA, "Wrong original owner path")
    inputs = SelectedBytes()
    for rel in (str(op.REGISTRY_PATH), str(op.LIFECYCLE_PATH), op.CONTRACT):
        inputs[rel] = checked(mim / rel, by_path[mim / rel])
    canonical = checked(args.canonical, OLD)
    require(canonical == blob(root, op.CANONICAL), "Canonical source differs")
    dispositions = list(
        csv.DictReader(
            io.StringIO(checked(args.dispositions, ORIGINAL_DISPOSITIONS).decode()), delimiter="\t"
        )
    )
    held = [
        row for row in dispositions if row["subject_id"] == SUBJECT and row["object_id"] == OBJECT
    ]
    require(
        len(held) == 1
        and held[0]["disposition"] == "WITHHOLD"
        and held[0]["owner_record_sha256"] == OWNER_SHA,
        "Original hold differs",
    )
    before = {
        op.CANONICAL: types.SimpleNamespace(content=subject_view(canonical)),
        op.SUPPRESSIONS: types.SimpleNamespace(content=subject_view(blob(root, op.SUPPRESSIONS))),
    }
    rows = {}
    products = {}
    for role, owner in (
        ("baseline", checked(paths[0], OWNER_SHA)),
        ("proposed", checked(args.corrected_owner, receipt["proposed_owner_sha256"])),
    ):
        raw = checked(
            args.projection / (role + ".sssom.tsv"), receipt["single_owner_tsv_sha256"][role]
        )
        suppressed = checked(
            args.projection / (role + ".suppressed_aliases.tsv"),
            receipt["single_owner_suppressions"][role]["sha256"],
        )
        loaded = types.SimpleNamespace(
            inputs=inputs,
            before=before,
            records={OWNER: api.load_yaml(owner)},
            owners={OWNER: types.SimpleNamespace(content=owner)},
            candidate=raw,
            sidecar=suppressed,
            manifest={"cas_dispositions": None},
            generation={"adoption": None},
            request={
                "generation": {"diagnostic_projection_sha256": sha(raw)},
                "historical_reviews": [],
            },
            history=[],
            successor=None,
        )
        selection = op._selection(loaded)
        require(
            len(selection["rows"]) == 1
            and all(not entries for entries in selection["suppression"].values()),
            "Subject row/suppression scope differs",
        )
        entry = selection["rows"][0]
        historical = entry["before_rows"]
        require(
            len(historical) == 1 and row_digest(historical[0]["row"]) == held[0]["row_sha256"],
            "Historical payload differs",
        )
        candidate = entry["candidate_row"]
        selected = entry["proposed_row"]
        require(
            selected["subject_id"] == SUBJECT
            and selected["object_id"] == OBJECT
            and entry["disposition"] is None,
            "Unassessed primary differs",
        )
        require(
            selected
            == dict(
                candidate,
                source="|".join(
                    dict.fromkeys(
                        (historical[0]["row"]["source"] + "|" + candidate["source"]).split("|")
                    )
                ),
                comment=" ".join(
                    dict.fromkeys(
                        v for v in (historical[0]["row"]["comment"], candidate["comment"]) if v
                    )
                ),
            ),
            "Native provenance union differs",
        )
        rows[role] = selected
        products[role] = {
            "owner_sha256": sha(owner),
            "physical_projection_sha256": sha(raw),
            "physical_suppression_sha256": sha(suppressed),
            "generated_row_sha256": row_digest(candidate),
            "selected_row_sha256": row_digest(selected),
        }
        if role == "baseline":
            native = op.read_sssom(Path("archived"), content=subject_view(archived))[2]
            require(
                native == [candidate] and row_digest(candidate) == receipt["before_row_sha256"],
                "Physical archived row differs",
            )
        else:
            require(
                row_digest(candidate) == receipt["proposed_row_sha256"],
                "Physical corrected row differs",
            )
    selected = rows["proposed"]
    names = selected["other"].split("|")
    prior = rows["baseline"]["other"].split("|")
    removed = sorted(set(prior) - set(names))
    require(
        len(names) == 20
        and removed == ["Niacor", "Niaspan"]
        and names == [name for name in prior if name not in removed],
        "Unexpected change in label content/order",
    )
    require(
        "Nicotinate" not in names and "Nicotinate" in historical[0]["row"]["other"].split("|"),
        "Historical rejected alias returned",
    )
    require(
        selected["mapping_date"] == "2026-12-09" and selected["validation_method"] == "",
        "Current date/stamp differs",
    )
    capture.verify()
    result = {
        "scope": "Native MIM publication selection for a single generated owner after a proposed source edit, using that subject's original canonical history. The complete corrected source, generation and publication have not been applied.",
        "selector_revision": REV,
        "selector_sha256": sha(
            blob(root, "src/mediaingredientmech/curate/stable_sssom_publication.py")
        ),
        "claw_revision": receipt["claw_revision"],
        "scope_projection_receipt_sha256": RECEIPT,
        "baseline_whole_scoped_manifest_sha256": receipt["generation_sha256"],
        "baseline_whole_scoped_table_sha256": sha(archived),
        "baseline_whole_scoped_owners": len(manifest["owner_subjects"]),
        "rows_in_corrected_projection": 1,
        "canonical_sha256": OLD,
        "original_dispositions_sha256": ORIGINAL_DISPOSITIONS,
        "original_withheld_row": {
            key: held[0][key] for key in ("source_position", "row_sha256", "disposition")
        },
        "registry_sha256": sha(inputs[str(op.REGISTRY_PATH)]),
        "lifecycle_sha256": sha(inputs[str(op.LIFECYCLE_PATH)]),
        "stable_contract_sha256": sha(inputs[op.CONTRACT]),
        "products": products,
        "historical_date": historical[0]["row"]["mapping_date"],
        "historical_source": historical[0]["row"]["source"],
        "generated_source": candidate["source"],
        "selected_row": selected,
        "retained_alternate_names": len(names),
        "removed_brands": removed,
        "historical_rejected_alias_reintroduced": False,
        "additional_release_decisions": 0,
        "additional_source_bindings": 0,
        "selection_disposition": entry["disposition"],
    }
    with args.output.open("x") as handle:
        handle.write(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False) + "\n")
    require(json.loads(args.output.read_bytes()) == result, "Persisted source selection differs")
    print(products["proposed"]["selected_row_sha256"], sha(args.output.read_bytes()))


if __name__ == "__main__":
    main()
