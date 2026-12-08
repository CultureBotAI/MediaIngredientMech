"""Project the December 2026 reviewed Rhea material owners and their source category into flat files."""

import argparse
import csv
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_selected_substrate_flat_rows as flat  # noqa: E402

BASE = "2d542a71e0fd34309c1345ac48e134a20f0b177e"
REVISION = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
FLAT_BASE = "8bf32cead252997674daa1967fec3df39b02e629"
REPORTS = "reports/rhea_chemical_inventory_20261208/"
READBACK = "88ece92040e09a4422d64c67cdb0e08717601267e441f1adad379587340bb460"
REVIEW = "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be"
CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
TABLE = "material_inventory_categories.tsv"
COLUMNS = (
    "mim_id",
    "native_identifier",
    "record_mapping_status",
    "inventory_category",
    "source",
    "source_role",
    "source_material_id",
    "source_evidence_sha256",
    "identity_evidence_sha256",
    "owner_sha256",
)


def records(members, revision=REVISION):
    """Read only selected owner blobs, in bounded groups, without checking out other source data."""
    for start in range(0, len(members), 100):
        batch = members[start : start + 100]
        queries = []
        for _, member in batch:
            path = member["owner_path"]
            flat.require(
                re.fullmatch(r"data/ingredients/mapped/[^/\r\n\0]+\.yaml", path),
                "Unexpected owner path",
            )
            queries.append(f"{revision}:{path}\n".encode())
        data = subprocess.check_output(
            ["git", "-C", str(flat.REPO), "cat-file", "--batch"], input=b"".join(queries)
        )
        stream = io.BytesIO(data)
        for identifier, member in batch:
            _, kind, size = stream.readline().split()
            flat.require(kind == b"blob", "Missing reviewed material record")
            raw = stream.read(int(size))
            flat.require(
                flat.sha(raw) == member["owner_sha256"] and stream.read(1) == b"\n",
                "Invalid owner digest",
            )
            yield (
                identifier,
                member,
                yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)),
            )
        flat.require(not stream.read(1), "Unexpected material record bytes")


def projection(only=None):
    """Reconcile the complete scientific and mint scopes before selecting any output owners."""
    raw = flat.blob(REVISION, REPORTS + "native-readback.json")
    flat.require(flat.sha(raw) == READBACK, "Changed native owner readback")
    proof = json.loads(raw)
    raw = flat.blob(REVISION, REPORTS + "reviewed-materials.tsv")
    flat.require(
        flat.sha(raw) == proof["manifest_sha256"] == REVIEW and proof["baseline"] == BASE,
        "Changed chemical review",
    )
    approved = {
        r["source_id"]: r
        for r in flat.parsed(raw, "\t")
        if r["action"] in ("EXISTING_OWNER", "NEW_DISTINCT")
    }
    owners = proof["owners"]
    flat.require(
        not proof["writer_hold_source_ids"]
        and proof["source_binding_edges_added"] == 0
        and {r["source_id"] for r in owners.values()} == approved.keys()
        and len(owners) == len(approved) == 5529,
        "Unreconciled material scope",
    )
    base = flat.blob(BASE, flat.REGISTRY)
    ledger = flat.blob(REVISION, flat.REGISTRY)
    flat.require(
        base == flat.blob(FLAT_BASE, flat.REGISTRY)
        and ledger.startswith(base)
        and flat.sha(ledger) == proof["registry_sha256"],
        "Unexpected mint history",
    )
    added = flat.parsed(base.splitlines(keepends=True)[0] + ledger[len(base) :], "\t")
    new = {r["mim_id"] for r in added if r["status"] == "active"}
    flat.require(
        len(new) == len(added) == proof["new_owners"]
        and new == {i for i, v in owners.items() if v["new_owner"]},
        "Incomplete new-owner coverage",
    )
    if only:
        flat.require(only in owners, "Requested owner is outside the reviewed scope")
    members = sorted((i, v) for i, v in owners.items() if not only or i == only)
    rows, additions = [], []
    for owner, member, record in records(members):
        sid = member["source_id"]
        review = approved[sid]
        flat.require(
            record["mim_id"] == member["mim_id"] == owner
            and record["preferred_term"] == member["label"]
            and record["mapping_status"] == member["record_mapping_status"] == "MAPPED"
            and sid == member["chebi_id"] == record["ontology_mapping"]["ontology_id"]
            and record["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
            and member["inventory_categories"] == record["inventory_categories"] == [CATEGORY],
            "Material identity or source category differs",
        )
        event = record["curation_history"][-1]
        evidence = event["inventory_category_evidence"]
        flat.require(
            event["action"] == "RECORDED_REACTION_INPUT_CATEGORY"
            and event["curator"]
            and event["timestamp"]
            and evidence
            == {
                "category": CATEGORY,
                "source": "Rhea",
                "source_role": review["role"],
                "source_material_id": sid,
                "source_evidence_sha256": review["source_evidence_sha256"],
                "identity_evidence_sha256": review["identity_evidence_sha256"],
            }
            and review["role"] == "reaction_input",
            "Native and reviewed category evidence differ",
        )
        rows.append(
            (
                owner,
                record["identifier"],
                record["mapping_status"],
                CATEGORY,
                "Rhea",
                review["role"],
                sid,
                evidence["source_evidence_sha256"],
                evidence["identity_evidence_sha256"],
                member["owner_sha256"],
            )
        )
        if owner in new:
            flat.require(
                review["action"] == "NEW_DISTINCT"
                and record["identifier"] == sid
                and record["ingredient_type"] == "SINGLE_INGREDIENT"
                and not record.get("components")
                and not record.get("occurrence_statistics"),
                "New rows require a reviewed standalone chemical",
            )
            additions.append((record, member["owner_path"].removeprefix("data/ingredients/")))
        else:
            flat.require(
                review["action"] == "EXISTING_OWNER" and review["owner_id"] == owner,
                "Unexpected prior owner",
            )
    output = io.StringIO(newline="")
    writer = csv.writer(output, delimiter="\t", lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(rows)
    data = output.getvalue().encode()
    flat.require(
        list(csv.reader(io.StringIO(data.decode()), delimiter="\t"))
        == [list(COLUMNS), *[list(r) for r in rows]],
        "Category readback differs",
    )
    return data, additions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", help="Project just one reviewed permanent owner")
    args = parser.parse_args()
    categories, additions = projection(args.only)
    args.flat_base, args.revision = FLAT_BASE, REVISION
    with tempfile.TemporaryDirectory() as temporary:
        lists, browser, rename = flat.maintained_exporters(Path(temporary).resolve())
        outputs, _ = (
            flat.assemble_records(args, additions, lists, browser) if additions else ({}, set())
        )
        outputs[TABLE] = categories
        flat.publish(outputs, args.out, rename)
    print(json.dumps({n: flat.sha(data) for n, data in sorted(outputs.items())}, sort_keys=True))


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
