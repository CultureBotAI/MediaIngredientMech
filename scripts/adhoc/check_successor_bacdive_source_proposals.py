"""Recheck the 131 original BacDive proposals for December KG-Microbe review, 2026-12-09.

Read the frozen role/identity inventory and original proposal evidence, both
MIM owner revisions, and December release decisions. Write a review queue and
counts to a new directory. No organism, assay result or recipe is exported.
"""

import argparse
import csv
import io
import json
import os
import re
import tarfile
import tempfile
from collections import defaultdict
from pathlib import Path

import yaml
from review_successor_new_rows import canonical, compact, digest, git, require

from mediaingredientmech.export.reviewed_sssom import row_sha256

ROOT = Path(__file__).resolve().parents[2]
OLD = "865c13d8e6be03144d555babcc4e916ba98eef68"
CURRENT = "783620bbf7b891aca8e849891b40f255c98f6e98"
INPUTS = {
    "bacdive.tsv": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
    "bacdive-final-source-bindings/outcomes.json": "76c38a823f6fe2449a93f3022df94ef6f1444ce475ebd553bb57db81f38d83b8",
    "bacdive-final-source-bindings/proposed-bindings.tsv": "369b9406d439694a570c21cef8ad671ea3701fba6e906dad734d9ebd3d0249d7",
    "assay_kits_simple.json": "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205",
}


def owners_at(revision, selected):
    result = {}
    archive = git(ROOT, "archive", "--prefix=data/ingredients/", revision + ":data/ingredients")
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for item in tar:
            if not item.isfile() or not item.name.endswith(".yaml"):
                continue
            raw = tar.extractfile(item).read()
            keys = re.findall(rb"^mim_id: (MIM:\d{7})$", raw, re.M)
            require(len(keys) == 1, "Missing or ambiguous MIM accession")
            key = keys[0].decode()
            if key in selected:
                require(key not in result, "Duplicate selected native owner")
                result[key] = (item.name, digest(raw), yaml.safe_load(raw))
    require(result.keys() == selected, f"Selected owners missing from {revision}")
    return result


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"))


def check(top, catalogue_path, only):
    raw = {}
    for name, pin in INPUTS.items():
        path = top / name
        if name == "assay_kits_simple.json":
            path = catalogue_path
        elif name == "bacdive.tsv" and (top / "source-inputs" / name).is_file():
            path = top / "source-inputs" / name
        raw[name] = path.read_bytes()
        require(digest(raw[name]) == pin, f"Changed input {name}")
    vocab = defaultdict(list)
    for row in tsv(raw["bacdive.tsv"]):
        vocab[row["source_id"]].append(row)
    require(len(vocab) == 1118, "Unexpected BacDive inventory")
    decisions = {
        r["source_id"]: r for r in json.loads(raw["bacdive-final-source-bindings/outcomes.json"])
    }
    catalogue = json.loads(raw["assay_kits_simple.json"])["metabolites"]
    proposals = tsv(raw["bacdive-final-source-bindings/proposed-bindings.tsv"])
    require(
        len(proposals) == len({r["source_id"] for r in proposals}) == 131,
        "Unexpected proposal cohort",
    )
    selected = [p for p in proposals if only is None or p["source_id"] == only]
    require(selected, "Unknown source key")
    ids = {p["mim_id"] for p in selected}
    old, current = owners_at(OLD, ids), owners_at(CURRENT, ids)
    source = git(ROOT, "show", CURRENT + ":mappings/ingredient_mappings.sssom.tsv")
    review = json.loads(
        git(ROOT, "show", CURRENT + ":reports/successor_sssom_20261208/mapping-review.json")
    )
    require(review["source_sha256"] == digest(source), "Unrelated release decisions")
    row_index, exact_owners = defaultdict(list), defaultdict(set)
    for i, (r, decision) in enumerate(
        zip(canonical(source)[1], review["decisions"], strict=True), 1
    ):
        require(
            decision["source_position"] == i and decision["row_sha256"] == row_sha256(r),
            "Canonical row is not covered by its decision",
        )
        if r["predicate_id"] == "skos:exactMatch":
            row_index[r["subject_id"], r["object_id"]].append(decision)
            if decision["disposition"] == "SUPPORTED":
                exact_owners[r["object_id"]].add(r["subject_id"])
    output = []
    for proposal in selected:
        key, mim, target = (proposal[field] for field in ("source_id", "mim_id", "chebi_id"))
        original = decisions[key]
        require(
            original["outcome"] == "propose_original_bacdive_material_link"
            and digest(compact(original).encode()) == proposal["evidence_sha256"],
            "Proposal evidence differs",
        )
        material = catalogue[original["original_catalogue_position"]]
        fields = ("name", "chebi_id", "chebi_name", "pubchem_name", "pubchem_cid")
        chemical = {name: material[name] for name in fields}
        native_names = {r["label"] for r in vocab[key] if r["role"].startswith("native_tested_")}
        require(
            original["mim_id"] == mim
            and original["chebi_id"] == target
            and native_names == {material["name"]}
            and {"CHEBI:" + str(n).removeprefix("CHEBI:") for n in material["chebi_id"]} == {target}
            and digest(compact(chemical).encode()) == original["original_catalogue_identity_sha256"]
            and material["utilization_test_types"]
            and any(n > 0 for n in material["utilization_count"]),
            "Original catalogue material identity or typed use differs",
        )
        native_targets = {
            row["target_id"] for row in vocab[key] if row["role"].startswith("native_tested_")
        }
        source_digest = digest(
            compact(sorted(vocab[key], key=lambda r: tuple(r.values()))).encode()
        )
        require(
            native_targets == {target} and source_digest == original["source_material_rows_sha256"],
            "Source substrate identifier or original evidence differs",
        )
        _, before, previous = old[mim]
        path, now, record = current[mim]
        require(before == original["owner_digests"][OLD], "Foreign historical native owner")
        exact = row_index[mim, target]
        require(
            len(exact) <= 1
            and all(
                d["owner_record"] == path and review["record_inputs"][path] == now for d in exact
            ),
            "Unbound December owner",
        )
        changed_fields = sorted(
            k for k in set(previous) | set(record) if previous.get(k) != record.get(k)
        )
        output.append(
            {
                "source_key_sha256": digest(key.encode()),
                "mim_id": mim,
                "provider_target": target,
                "original_proposal_sha256": proposal["evidence_sha256"],
                "old_owner_sha256": before,
                "december_owner_sha256": now,
                "changed_owner_fields": "|".join(changed_fields),
                "native_primary_matches_target": record["identifier"] == target,
                "december_exact_position": exact[0]["source_position"] if exact else None,
                "december_exact_disposition": exact[0]["disposition"] if exact else "NO_ROW",
                "supported_exact_mim_owners_of_target": len(exact_owners[target]),
                "current_source_action": "proposal_for_source_review",
            }
        )
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--catalogue", required=True, type=Path)
    parser.add_argument("--only-source")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    require(not args.output.exists(), "Choose a new directory")
    items = check(args.inventory, args.catalogue, args.only_source)
    groups = defaultdict(list)
    for r in items:
        group = (
            r["old_owner_sha256"] == r["december_owner_sha256"],
            r["native_primary_matches_target"],
            r["december_exact_disposition"],
            r["supported_exact_mim_owners_of_target"],
        )
        groups[group].append(r["mim_id"])
    summary = {
        "current_revision": CURRENT,
        "original_revision": OLD,
        "sources": len(items),
        "distinct_mim_owners": len({r["mim_id"] for r in items}),
        "distinct_chebi_targets": len({r["provider_target"] for r in items}),
        "input_sha256": INPUTS,
        "source_admissions_added": 0,
        "groups": [
            {
                "identical_owner_bytes": unchanged,
                "primary_matches": primary,
                "exact_row": vote,
                "supported_exact_owners": n_owners,
                "sources": len(members),
                "distinct_mim_owners": len(set(members)),
            }
            for (unchanged, primary, vote, n_owners), members in sorted(groups.items())
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        stage = Path(tmp) / "output"
        stage.mkdir()
        with (stage / "proposals.tsv").open("x", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=list(items[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(items)
        (stage / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        os.rename(stage, args.output)
    print(json.dumps(summary["groups"]))
