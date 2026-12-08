"""Project the three 2026-12-08 reviewed whole source-local classes as externally unmapped native owners."""

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_reviewed_local_polymer_flat as earlier  # noqa: E402

flat = earlier.flat
classes = earlier.classes
NATIVE = "957dd442950317fad86a142110fff12b18915fb8"
PRIOR = "d35be1111eaea2a664a04d7f753bf60953d20b5e"
REPORT = "reports/rhea_additional_source_local_materials_20261208/"
PROOF = "adafcc05bc33e37e92115d163af654ad5028b63cfbcdd53dc11ec7d945b239b9"
REVIEW = "3b4e8b3338452814c29405b88596799d233350d4901db18ee804607bfc5d3a6d"


def members(only):
    raw = flat.blob(NATIVE, REPORT + "native-readback.json")
    review = flat.blob(NATIVE, REPORT + "reviewed-materials.json")
    flat.require(
        flat.sha(raw) == PROOF and flat.sha(review) == REVIEW, "Unreviewed source material package"
    )
    proof = json.loads(raw)
    owners = proof["owners"]
    scientific = {r["row"]["source_id"]: r for r in json.loads(review)}
    flat.require(
        len(owners) == len(scientific) == proof["new_owners"] == 3
        and proof["existing_owners"]
        == proof["external_assertions_added"]
        == proof["source_binding_edges_added"]
        == 0
        and {m["source_id"] for m in owners.values()} == set(scientific)
        and proof["registry_count"] == 9979,
        "Changed subject or mapping scope",
    )
    initial = flat.blob(PRIOR, flat.REGISTRY)
    final = flat.blob(NATIVE, flat.REGISTRY)
    flat.require(
        final.startswith(initial)
        and initial == flat.blob(proof["baseline"], flat.REGISTRY)
        and flat.sha(final) == proof["registry_sha256"],
        "Changed original registry",
    )
    minted = flat.parsed(initial.splitlines(keepends=True)[0] + final[len(initial) :], "\t")
    flat.require(
        len(minted) == 3
        and {r["mim_id"] for r in minted if r["status"] == "active"} == set(owners),
        "Changed native owner mint set",
    )
    mapping = flat.blob(NATIVE, earlier.SSSOM)
    first = {
        line.split(b"\t", 1)[0].decode()
        for line in mapping.splitlines()
        if not line.startswith(b"#")
    }
    flat.require(
        mapping == flat.blob(PRIOR, earlier.SSSOM)
        and flat.sha(mapping) == proof["canonical_sssom_sha256"]
        and first.isdisjoint(owners),
        "New source-local external assertion",
    )
    flat.require(only is None or only in owners, "Unqualified material owner")
    selected = []
    for mid, original in sorted(owners.items()):
        if only and only != mid:
            continue
        member = original["owner_path"]
        flat.require(
            re.fullmatch(r"data/ingredients/unmapped/[^/\r\n\0]+\.yaml", member),
            "Invalid source-local path",
        )
        data = flat.blob(NATIVE, member)
        flat.require(flat.sha(data) == original["owner_sha256"], "Changed physical owner")
        rec = yaml.safe_load(data)
        src = scientific[original["source_id"]]
        row = src["row"]
        sid = row["whole_material_id"]
        digest = flat.sha(
            json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        )
        scope = row["source_local_class_proof"]
        flat.require(
            digest == src["row_sha256"] == original["identity_evidence_sha256"]
            and row["role"] == "reaction_input"
            and row["original_role_sha256"] == original["source_evidence_sha256"]
            and row["disposition"] == "PROPOSE_SOURCE_LOCAL_UNMAPPED"
            and not scope["external_exact_mappings"]
            and not scope["explicit_prior_withhold"]
            and scope["fixed_chain_length"] is None
            and scope["fixed_formula"] is None,
            "Unqualified variable polymer scope",
        )
        identifier = original["native_identifier"]
        flat.require(re.fullmatch(r"UNMAPPED_[0-9]{4,}", identifier), "Missing native placeholder")
        ev = earlier.validate_owner_fields(rec, original, mid, sid, identifier)
        flat.require(
            rec["preferred_term"] == row["safe_material_label"]
            and ev["source_name_sha256"] == row["original_name_sha256"]
            and ev["polymer_index"] == row["polymer_index"],
            "Changed original polymer name or scope",
        )
        selected.append((mid, rec, original, ev))
    return selected


def project(only):
    selected = members(only)
    records = [(r, m["owner_path"].removeprefix("data/ingredients/")) for _, r, m, _ in selected]
    with tempfile.TemporaryDirectory() as temporary:
        lists, browser, rename = flat.maintained_exporters(Path(temporary).resolve())
        files, ids = flat.assemble_records(
            argparse.Namespace(revision=NATIVE, flat_base=PRIOR), records, lists, browser
        )
    flat.require(ids == {mid for mid, _, _, _ in selected}, "Flat owner membership differs")
    category_name = classes.previous.TABLE
    filenames = (category_name, classes.CLASS_TABLE)
    previous = {n: flat.blob(PRIOR, "docs/data/" + n) for n in filenames}
    flat.require(
        flat.sha(previous[category_name])
        == "fcc80a163588db787bbb20bb1d0446b8445d640dc4e3f2f1ff34c3808b721e58"
        and flat.sha(previous[classes.CLASS_TABLE])
        == "d9e69495c8a4debccebc4ffc1490c5338acc881d34d45337d54f0042328b42f5",
        "Changed prior table bytes",
    )
    cats = []
    types = []
    for mid, r, m, ev in selected:
        cats.append(
            [
                mid,
                r["identifier"],
                "UNMAPPED",
                ev["category"],
                ev["source"],
                ev["source_role"],
                ev["source_material_id"],
                ev["source_evidence_sha256"],
                ev["identity_evidence_sha256"],
                m["owner_sha256"],
            ]
        )
        types.append([mid, "CHEMICAL_CLASS", r["identifier"], "UNMAPPED", "", m["owner_sha256"]])
    files[category_name] = previous[category_name] + classes.tsv(cats)
    files[classes.CLASS_TABLE] = previous[classes.CLASS_TABLE] + classes.tsv(types)
    flat.require(
        [list(r.values()) for r in earlier.category_rows(files[category_name])[6695:]] == cats
        and earlier.class_rows(files[classes.CLASS_TABLE])[619:] == types,
        "Physical type/category rows differ",
    )
    for scope in ("all", "unmapped"):
        n = scope + "_ingredients.json"
        now = json.loads(files[n])
        before = json.loads(flat.blob(PRIOR, "docs/data/" + n))
        additions = [r for r in now if r["mim_id"] in ids]
        flat.require(
            len(additions) == len(ids)
            and [r for r in now if r["mim_id"] not in ids] == before
            and all(
                r["mapping_status"] == "UNMAPPED"
                and not r["ontology_id"]
                and r["occurrence_statistics_state"] == "MISSING"
                for r in additions
            ),
            "Ambiguous or externally mapped addition",
        )
    return files, rename, sorted(ids)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--verify", type=Path)
    p.add_argument("--only")
    p.add_argument("--receipt", type=Path)
    a = p.parse_args()
    files, rename, ids = project(a.only)
    if a.out:
        flat.publish(files, a.out, rename)
    dest = a.out or a.verify
    for n, raw in files.items():
        flat.require((dest / n).read_bytes() == raw, "Flat product differs: " + n)
    if a.receipt:
        result = {
            "native_revision": NATIVE,
            "prior_flat_revision": PRIOR,
            "native_owner_readback_sha256": PROOF,
            "scientific_review_sha256": REVIEW,
            "mim_ids": ids,
            "chemical_class_rows": 619 + len(ids),
            "category_rows": 6695 + len(ids),
            "flat_owners": len(json.loads(files["all_ingredients.json"])),
            "native_owners": 9979,
            "external_assertions_added": 0,
            "source_binding_edges_added": 0,
            "products": {n: flat.sha(raw) for n, raw in sorted(files.items())},
        }
        with a.receipt.open("x") as out:
            json.dump(result, out, indent=2, sort_keys=True)
            out.write("\n")


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
