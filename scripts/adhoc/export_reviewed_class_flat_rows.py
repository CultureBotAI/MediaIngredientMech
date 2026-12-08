"""Export and read back the reviewed class cohort against the previous permanent-owner flat files, 2026-12-08."""

import argparse
import csv
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_reviewed_reaction_flat_rows as previous  # noqa: E402
import export_selected_substrate_flat_rows as flat  # noqa: E402
from verify_reviewed_reaction_flat_rows import category_rows  # noqa: E402

NATIVE = "a8a8d15c36d1f28bf566c5fa1b9d2737fe90267b"
PRIOR = "5f781acc6b2a3fab111403e5c4b508dbb3711004"
REPORT = "reports/reviewed_rhea_classes_20261208/"
READBACK = "05c81929b01aaa476889330c33bef758b645d49117f311c8b438859037d55bcb"
MANIFEST = "fd01ad2a5c71fcbda326a4f0c3757df73424e4dfb5e4788debb92c2d5fc2bff6"
CLASS_TABLE = "reviewed_material_classes.tsv"
CLASS_COLUMNS = (
    "mim_id",
    "ingredient_type",
    "native_identifier",
    "record_mapping_status",
    "definition_sha256",
    "owner_sha256",
)
PREVIOUS_CATEGORIES = "5ce50590751c4710d131984dfff2f483debe661fe659faf71c969995addd877d"


def tsv(rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerows(rows)
    return out.getvalue().encode()


def scoped_records(only):
    """Bind each new class to its original material review, complete registry and physical owner."""
    raw = flat.blob(NATIVE, REPORT + "native-readback.json")
    flat.require(flat.sha(raw) == READBACK, "Changed native readback")
    proof = json.loads(raw)
    manifest = flat.blob(NATIVE, REPORT + "full-review/residual.tsv")
    flat.require(
        flat.sha(manifest) == proof["original_review_manifest_sha256"] == MANIFEST,
        "Changed class manifest",
    )
    roster = {
        r["source_id"]: r
        for r in flat.parsed(manifest, "\t")
        if r["action"] in {"EXISTING_AT_DECLARED_SCOPE", "PROPOSE_AT_DECLARED_SCOPE"}
        and r["identity_scope"] == "chemical_class"
    }
    owners = proof["owners"]
    held = proof["existing_holds"]
    flat.require(
        len(owners) == proof["new_owners"] == 618
        and proof["existing_owners"] == 0
        and proof["source_binding_edges_added"] == 0
        and set(held) == {"CHEBI:15889", "CHEBI:28034"},
        "Wrong native class cohort",
    )
    flat.require(
        set(roster) == {v["source_id"] for v in owners.values()} | set(held)
        and not set(held).intersection(v["source_id"] for v in owners.values()),
        "Scope includes a held class",
    )
    old = flat.blob(PRIOR, flat.REGISTRY)
    new = flat.blob(NATIVE, flat.REGISTRY)
    flat.require(
        new.startswith(old)
        and flat.sha(new) == proof["registry_sha256"]
        and flat.blob(proof["baseline"], flat.REGISTRY) == old,
        "Changed original registry",
    )
    mints = flat.parsed(old.splitlines(keepends=True)[0] + new[len(old) :], "\t")
    flat.require(
        len(mints) == len(owners)
        and {r["mim_id"] for r in mints if r["status"] == "active"} == set(owners),
        "Mint membership differs",
    )
    flat.require(only is None or only in owners, "Unreviewed class requested")
    selection = sorted((mid, v) for mid, v in owners.items() if only is None or mid == only)
    additions, categories, classes = [], [], []
    for mid, member, record in previous.records(selection, NATIVE):
        sid = member["source_id"]
        reviewed = roster[sid]
        expected = {
            "category": previous.CATEGORY,
            "source": "Rhea",
            "source_role": "reaction_input",
            "source_material_id": sid,
            "source_evidence_sha256": reviewed["source_evidence_sha256"],
            "identity_evidence_sha256": reviewed["material_proof_sha256"],
        }
        event = record["curation_history"][-1]
        flat.require(
            record["mim_id"] == mid == member["mim_id"]
            and member["new_owner"]
            and record["ingredient_type"] == member["ingredient_type"] == "CHEMICAL_CLASS"
            and record["mapping_status"] == member["record_mapping_status"] == "MAPPED"
            and reviewed["action"] == "PROPOSE_AT_DECLARED_SCOPE",
            "Owner type, status or material scope differs",
        )
        flat.require(
            record["identifier"]
            == member["chebi_id"]
            == sid
            == record["ontology_mapping"]["ontology_id"]
            and record["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
            and member["label"] == record["preferred_term"] == reviewed["preferred_name"],
            "Chemical class identity differs",
        )
        flat.require(
            record["inventory_categories"] == member["inventory_categories"] == [previous.CATEGORY]
            and event["action"] == "RECORDED_REACTION_INPUT_CATEGORY"
            and event["inventory_category_evidence"] == expected
            and member["authority_definition_sha256"] == reviewed["authority_definition_sha256"]
            and member["identity_evidence_sha256"] == expected["identity_evidence_sha256"]
            and member["source_evidence_sha256"] == expected["source_evidence_sha256"],
            "Category or authority evidence differs",
        )
        flat.require(
            not any(
                record.get(key)
                for key in ("components", "chemical_properties", "occurrence_statistics")
            ),
            "Physical class carries individual compound or occurrence data",
        )
        additions.append((record, member["owner_path"].removeprefix("data/ingredients/")))
        categories.append(
            (
                mid,
                sid,
                "MAPPED",
                previous.CATEGORY,
                "Rhea",
                "reaction_input",
                sid,
                expected["source_evidence_sha256"],
                expected["identity_evidence_sha256"],
                member["owner_sha256"],
            )
        )
        classes.append(
            (
                mid,
                "CHEMICAL_CLASS",
                sid,
                "MAPPED",
                member["authority_definition_sha256"],
                member["owner_sha256"],
            )
        )
    return additions, categories, classes


def projected(only):
    additions, rows, classes = scoped_records(only)
    prior = flat.blob(PRIOR, "docs/data/" + previous.TABLE)
    flat.require(
        flat.sha(prior) == PREVIOUS_CATEGORIES and len(category_rows(prior)) == 5529,
        "Changed original source category table",
    )
    with tempfile.TemporaryDirectory() as temporary:
        lists, browser, rename = flat.maintained_exporters(Path(temporary).resolve())
        args = argparse.Namespace(flat_base=PRIOR, revision=NATIVE)
        result, ids = flat.assemble_records(args, additions, lists, browser)
    flat.require(ids == {r[0] for r in classes}, "Class flat row membership differs")
    result[previous.TABLE] = prior + tsv(rows)
    result[CLASS_TABLE] = tsv([CLASS_COLUMNS, *classes])
    flat.require(
        len(category_rows(result[previous.TABLE])) == 5529 + len(rows),
        "Changed physical category width",
    )
    flat.require(
        list(csv.reader(io.StringIO(result[CLASS_TABLE].decode()), delimiter="\t"))
        == [list(CLASS_COLUMNS), *[list(r) for r in classes]],
        "Class table readback differs",
    )
    return result, rename


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--verify", type=Path)
    p.add_argument("--only")
    args = p.parse_args()
    result, rename = projected(args.only)
    if args.out:
        flat.publish(result, args.out, rename)
    else:
        for name, data in result.items():
            flat.require(
                (args.verify / name).read_bytes() == data, "Class flat file differs: " + name
            )
    print(json.dumps({n: flat.sha(data) for n, data in sorted(result.items())}, sort_keys=True))


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
