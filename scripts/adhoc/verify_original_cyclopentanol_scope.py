"""Verify MIM #1740's original 794 scope observations, 2026-12-09.

Inputs are the retained original Git objects, native source publication, ordinary
round trips, M5 registry catalog and selected mapping dispositions. Emit JSON.
"""

import argparse
import copy
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml

OWNER = "MIM:0000794"
OWNER_PATH = "data/ingredients/mapped/CyclopentanolCO2.yaml"
BEFORE = "ebd3fea0f08f3caec76a8573bd8a63af2d3b8350"
AFTER = "104eccc1518277a005736b16909e078937cb1872"
CATALOG = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
KGM = "11291bd9d3329ea2b4d0c0de0136a68b66428404"
CANDIDATE = "783620bbf7b891aca8e849891b40f255c98f6e98"
PREIMAGE = "5570d5937468d6b0a22f33a0df261bf637e934077140124f35b8004a2e67b294"
POSTIMAGE = "66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c"
PUBLICATION = "73e5ff725af84770dc8c14dc75fc1fc0841034f465f45baf796efd99b6e9548f"
MANIFEST = "95f753b552e184a45ec449ada21bc565b6780411894a6ae36a386dd446abdcf4"
TABLE = "0fb4fd9f23417b0f6e320f1b7bcdcb0f134ad29ec6cf6ed9324142dbbb22c22c"
READBACK = "c43b3cb34f8e9e769623ac515af4c2dec9fe81028014a23a8aeee2d3e1dff4a0"
DISPOSITIONS = "0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61"
EXPORTS = {
    "before": (
        "batch-roundtrip",
        "175c57b9c255a1c98454af3e2222472257ab533ed0324134fcdaf569c64bf079",
    ),
    "after": (
        "component-correction",
        "9c1e74d3ca5e718ac413b4d159b96d2fff213f0b142aa3d9975445140855d911",
    ),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(raw, expected, name):
    require(hashlib.sha256(raw).hexdigest() == expected, f"{name}: SHA-256 mismatch")
    return raw


def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo)


def selected(rows, field, value):
    hits = [r for r in rows if r.get(field) == value]
    require(len(hits) == 1, f"{field}={value}: expected exactly one match")
    return hits[0]


def tsv(raw):
    return csv.DictReader(io.StringIO(raw.decode()), delimiter="\t")


def verify(args):
    def from_git(rev, digest):
        return checked(git(args.repo, "show", f"{rev}:{OWNER_PATH}"), digest, rev)

    def from_catalog(name, digest):
        return checked((args.catalog / name).read_bytes(), digest, name)

    require(git(args.repo, "rev-parse", AFTER + "^").decode().strip() == BEFORE, "parent differs")
    git(args.repo, "merge-base", "--is-ancestor", AFTER, CATALOG)
    require(
        not git(
            args.repo,
            "log",
            "--first-parent",
            "--format=%H",
            f"{AFTER}..{CATALOG}",
            "--",
            OWNER_PATH,
        ).strip(),
        "intervening mainline owner change",
    )
    before = yaml.safe_load(from_git(BEFORE, PREIMAGE))
    after = yaml.safe_load(from_git(AFTER, POSTIMAGE))
    from_git(CATALOG, POSTIMAGE)
    from_git(CANDIDATE, POSTIMAGE)
    require(before["mim_id"] == after["mim_id"] == OWNER, "owner ID differs")
    expected = copy.deepcopy(before)
    component = selected(expected["components"], "component_id", "CHEBI:16133")
    require(component["reference_scope"] == "EXTERNAL_TERM", "original scope differs")
    component["reference_scope"] = "MIM_CATALOG"
    require(after == expected, "another original source field differs")

    original = json.loads(checked(args.publication.read_bytes(), PUBLICATION, "publication"))
    require(
        original["selection"]["context"]["owners"][OWNER_PATH] == PREIMAGE,
        "original selected preimage differs",
    )
    parsed = {}
    for label, (directory, digest) in EXPORTS.items():
        path = args.roundtrips / directory / "mapped_ingredients.yaml"
        raw = checked(path.read_bytes(), digest, directory)
        aggregate = yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
        records = aggregate["ingredients"]
        require(len(records) == aggregate["total_count"] == 3169, "round-trip count differs")
        actual = selected(records, "mim_id", OWNER)
        require(
            actual == (before if label == "before" else after), f"original {label} export differs"
        )
        parsed[label] = {"mapped_records": len(records), "sha256": digest}

    manifest = json.loads(from_catalog("native-input-manifest.json", MANIFEST))
    require(
        manifest["mim_commit"] == CATALOG
        and manifest["kgm_commit"] == KGM
        and manifest["production_authorized"] is False
        and manifest["native_owner_sha256"][OWNER] == POSTIMAGE,
        "catalog does not bind original release owner",
    )
    row = selected(tsv(from_catalog("registered-materials.tsv", TABLE)), "mim_id", OWNER)
    require(
        row["native_record_sha256"] == POSTIMAGE and row["kgm_id"] == "MIM.ingredient:0000794",
        "material table disagrees with the original owner",
    )
    readback = json.loads(from_catalog("readback.json", READBACK))
    require(
        readback["native_input_manifest_sha256"] == MANIFEST
        and readback["registered_materials_sha256"] == TABLE
        and readback["nodes"] == len(manifest["native_owner_sha256"]),
        "catalog readback disagrees with original members",
    )
    decisions = checked(args.dispositions.read_bytes(), DISPOSITIONS, "release dispositions")
    decision = selected(tsv(decisions), "subject_id", OWNER)
    require(
        decision["owner_record"] == OWNER_PATH
        and decision["owner_record_sha256"] == POSTIMAGE
        and decision["source_position"] == "868"
        and decision["disposition"] == "WITHHOLD"
        and decision["object_id"] == "kgmicrobe.ingredient:cyclopentanol_co2",
        "reviewed release disposition differs",
    )
    return {
        "owner": OWNER,
        "source_path": OWNER_PATH,
        "original_change": {
            "parent": BEFORE,
            "commit": AFTER,
            "preimage_sha256": PREIMAGE,
            "postimage_sha256": POSTIMAGE,
            "selector": "components[component_id=CHEBI:16133].reference_scope",
            "before": "EXTERNAL_TERM",
            "after": "MIM_CATALOG",
            "entire_record_differs_only_at_selector": True,
            "original_predecessor_publication_sha256": PUBLICATION,
            "original_independent_roundtrips": parsed,
        },
        "historical_material_catalog_observation": {
            "mim_commit": CATALOG,
            "kgm_commit": KGM,
            "owner_postimage_sha256": POSTIMAGE,
            "registered_owners": len(manifest["native_owner_sha256"]),
            "kgm_id": row["kgm_id"],
            "native_input_manifest_sha256": MANIFEST,
            "registered_materials_sha256": TABLE,
            "readback_sha256": READBACK,
        },
        "subsequent_reviewed_mapping": {
            "mim_commit": CANDIDATE,
            "dispositions_sha256": DISPOSITIONS,
            "source_position": 868,
            "object_id": decision["object_id"],
            "disposition": "WITHHOLD",
        },
        "historical_assessed_owner_edit_application": None,
        "current_generation_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "publication", "roundtrips", "catalog", "dispositions"):
        parser.add_argument(f"--{name}", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
