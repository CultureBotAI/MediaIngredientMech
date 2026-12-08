"""Read back the Rhea flat exports against the independent native material review and prior flat files, 2026-12-08."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter
from pathlib import Path

NATIVE = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
PRIOR = "8bf32cead252997674daa1967fec3df39b02e629"
DIRECTORY = "reports/rhea_chemical_inventory_20261208/"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_rows(data, delimiter=","):
    return list(csv.DictReader(io.StringIO(data.decode(), newline=""), delimiter=delimiter))


def category_rows(data):
    columns = (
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
    require(
        data.endswith(b"\n") and b"\r" not in data and b"\x00" not in data,
        "Invalid category table line syntax",
    )
    lines = data.decode()[:-1].split("\n")
    require(lines[0] == "\t".join(columns), "Incorrect physical category header")
    rows = []
    for line in lines[1:]:
        fields = line.split("\t")
        require(len(fields) == len(columns), "Incorrect physical category row width")
        rows.append(dict(zip(columns, fields, strict=True)))
    return rows


def flat_products(directory, members, additions, prior_data):
    """Compare each added and historical ordinary flat row with its authority."""
    entries = {}
    for name in sorted(members):
        before, data = prior_data(name), (directory / name).read_bytes()
        if name.endswith(".md"):
            old = before.decode().splitlines()[7:]
            ns = data.decode().splitlines()
            new = ns[7:]
            terms = {r["chebi_id"]: r["label"] for r in additions.values()}
            extra = [line for line in new if line.split(" | ", 1)[0].removeprefix("| ") in terms]
            require(
                set(extra)
                == {
                    f"| {c} | {c} | {label} | MAPPED | CHEBI | EXACT_MATCH | Unknown (MISSING) |"
                    for c, label in terms.items()
                },
                "Markdown identity or missing-count presentation differs",
            )
            exclude = set(extra)
            require(
                [r for r in new if r not in exclude] == old
                and ns[3] == f"Total: {len(new)} ingredients",
                "Changed previous Markdown records",
            )
        else:

            def rows(value, member):
                if member.endswith(".csv"):
                    return read_rows(value)
                result = json.loads(value)
                return result["ingredients"] if member == "ingredients.json" else result

            old, new = rows(before, name), rows(data, name)
            field = "record_id" if name == "ingredients.json" else "mim_id"
            extra = [r for r in new if r[field] in additions]
            require(
                [r for r in new if r[field] not in additions] == old
                and {r[field] for r in extra} == additions.keys(),
                "Changed prior rows or new-owner membership",
            )
            for r in extra:
                n = additions[r[field]]
                require(
                    r["preferred_term"] == n["label"]
                    and r["mapping_status"] == "MAPPED"
                    and r["ontology_id"] == n["chebi_id"],
                    "Incorrect material identity",
                )
                if name == "label_index.csv":
                    require(
                        r["match_type"] == "preferred_term" and r["ambiguity"] == "unique",
                        "New name collision",
                    )
                elif name.endswith(".csv"):
                    require(
                        r["total_occurrences"] == r["media_count"] == "", "Unexpected flat counts"
                    )
                else:
                    require(
                        r["media_count"] is None
                        and r["total_occurrences"] is None
                        and r["occurrence_statistics_state"] == "MISSING",
                        "Unexpected occurrence evidence",
                    )
            if name == "ingredients.json":
                totals = json.loads(data)["metadata"]
                counts = Counter(r["mapping_status"] for r in new)
                require(
                    totals["total_ingredients"] == len(new)
                    and totals["status_counts"] == counts
                    and totals["mapped_count"] == counts["MAPPED"]
                    and totals["unmapped_count"] == counts["UNMAPPED"],
                    "Browser totals differ",
                )
        require(
            len(extra) == len(additions) and len(new) == len(old) + len(extra),
            "Repeated or missing flat rows",
        )
        entries[name] = {
            "previous": len(old),
            "added": len(extra),
            "rows": len(new),
            "sha256": sha(data),
        }
    return entries


def verify(repo, directory, only=None):
    def git(revision, path):
        return subprocess.check_output(["git", "-C", str(repo), "show", revision + ":" + path])

    source = git(NATIVE, DIRECTORY + "native-readback.json")
    require(
        sha(source) == "88ece92040e09a4422d64c67cdb0e08717601267e441f1adad379587340bb460",
        "Changed native authority",
    )
    native = json.loads(source)
    scoped = {i: r for i, r in native["owners"].items() if not only or i == only}
    require(
        scoped
        and not native["writer_hold_source_ids"]
        and native["source_binding_edges_added"] == 0,
        "Invalid selected material readback",
    )
    raw = git(NATIVE, DIRECTORY + "reviewed-materials.tsv")
    require(sha(raw) == native["manifest_sha256"], "Manifest and native readback disagree")
    science = {r["source_id"]: r for r in read_rows(raw, "\t")}
    table = "material_inventory_categories.tsv"
    data = (directory / table).read_bytes()
    cats = category_rows(data)
    require(
        cats and len(cats) == len(scoped) and [r["mim_id"] for r in cats] == sorted(scoped),
        "Category table schema or membership differs",
    )
    for row in cats:
        mid = row["mim_id"]
        n = scoped[mid]
        s = science[n["source_id"]]
        require(
            row["source_material_id"] == s["source_id"] == n["chebi_id"]
            and row["source"] == "Rhea"
            and row["source_role"] == s["role"] == "reaction_input"
            and n["inventory_categories"]
            == [row["inventory_category"]]
            == ["BIOCHEMICAL_REACTION_SUBSTRATE"]
            and n["record_mapping_status"] == row["record_mapping_status"] == "MAPPED"
            and row["owner_sha256"] == n["owner_sha256"]
            and row["source_evidence_sha256"] == s["source_evidence_sha256"]
            and row["identity_evidence_sha256"] == s["identity_evidence_sha256"],
            "Category row differs",
        )
        if n["new_owner"]:
            require(
                row["native_identifier"] == n["chebi_id"] and s["action"] == "NEW_DISTINCT",
                "New material differs",
            )
        else:
            require(
                s["owner_id"] == mid and s["action"] == "EXISTING_OWNER", "Earlier owner differs"
            )
            # The pre-existing native identifier may differ from the exact ChEBI mapping.
            from yaml import CSafeLoader, load

            old = load(git(PRIOR, n["owner_path"]), Loader=CSafeLoader)
            require(
                old["identifier"] == row["native_identifier"],
                "Changed historical ingredient identifier",
            )
    additions = {i: r for i, r in scoped.items() if r["new_owner"]}
    expected = {table}
    if additions:
        expected.update(
            x + "_ingredients." + e for x in ("all", "mapped") for e in ("csv", "json", "md")
        )
        expected.update({"ingredients.json", "label_index.csv"})
    require({p.name for p in directory.iterdir()} == expected, "Unexpected or missing flat file")
    prior_owners = {v["mim_id"] for v in json.loads(git(PRIOR, "docs/data/all_ingredients.json"))}
    entries = {table: {"rows": len(cats), "sha256": sha(data)}}
    entries.update(
        flat_products(
            directory, expected - {table}, additions, lambda name: git(PRIOR, "docs/data/" + name)
        )
    )
    prior = set(scoped) - set(additions)
    return {
        "native_revision": NATIVE,
        "flat_base": PRIOR,
        "native_readback_sha256": sha(source),
        "reviewed_materials_sha256": sha(raw),
        "categorized": len(scoped),
        "new_owners": len(additions),
        "existing_owners": len(prior),
        "existing_owners_absent_from_legacy_flat": sorted(prior - prior_owners),
        "products": entries,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repo", "tables", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--only")
    args = parser.parse_args()
    receipt = verify(args.repo, args.tables, args.only)
    with args.output.open("x") as out:
        json.dump(receipt, out, sort_keys=True, indent=2)
        out.write("\n")
    require(json.loads(args.output.read_bytes()) == receipt, "Receipt differs")
    print(sha(args.output.read_bytes()))
