"""Check the Rhea residual scope, 2026-12-07: original materials, proof bytes and donor ownership."""

import argparse
import csv
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from rhea_chemical_authority import native_index

DONOR = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
FIRST = "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be"
CHEBI = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
SOURCES = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"


def file_hash(file):
    with file.open("rb") as cursor:
        return hashlib.file_digest(cursor, "sha256").hexdigest()


def rows(file):
    with file.open(encoding="utf-8", newline="") as cursor:
        return list(csv.DictReader(cursor, delimiter="\t"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def main(args):
    folder = args.folder
    summary = json.loads((folder / "summary.json").read_bytes())
    base = folder.parent
    require(
        file_hash(args.chebi) == CHEBI and file_hash(base / "material-name-hashes.json") == SOURCES,
        "Authority receipt mismatch",
    )
    require(
        file_hash(base / "final/manifest.tsv") == FIRST
        and summary["first_manifest_sha256"] == FIRST,
        "Original curation changed",
    )
    first = {r["source_id"]: r for r in rows(base / "final/manifest.tsv")}
    source = {
        r["source_key"]: r
        for r in json.loads((base / "material-name-hashes.json").read_bytes())["cases"]
    }
    require(set(first) == set(source) and len(first) == 15555, "Original scope mismatch")
    expected = {
        sid
        for sid, r in first.items()
        if r["action"] not in {"NEW_DISTINCT", "EXISTING_OWNER", "ALREADY_CLASSED"}
    }
    records = rows(folder / "residual.tsv")
    check = {r["source_id"]: r for r in records}
    require(
        set(check) == expected and len(records) == len(expected) == 10026,
        "Residual loss or duplicate",
    )
    require(
        file_hash(folder / "residual.tsv") == summary["manifest_sha256"]
        and file_hash(folder / "positive-proofs.jsonl") == summary["positive_proofs_sha256"],
        "Data checksum mismatch",
    )
    proof_rows = [
        json.loads(line) for line in (folder / "positive-proofs.jsonl").read_text().splitlines()
    ]
    proofs = {r["source_id"]: r["proof"] for r in proof_rows}
    require(
        len(proofs) == len(proof_rows)
        and set(proofs) == {sid for sid, r in check.items() if r["action"] != "HOLD"},
        "Positive proof membership mismatch",
    )
    canary = rows(args.canary / "residual.tsv")
    require(
        len(canary) == 1 and check[canary[0]["source_id"]] == canary[0], "Positive canary changed"
    )
    owners, _, _, ledger = native_index(args.repo, DONOR, 8818)
    require(
        ledger == summary["native_registry_sha256"] and summary["native_donor"] == DONOR,
        "Physical donor mismatch",
    )
    scopes = Counter()
    class_with_fixed_readback = []
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, r in check.items():
            require(
                source[sid]["whole_source_id"] == r["whole_material_id"]
                and source[sid]["name_sha256"] == r["original_name_sha256"]
                and first[sid]["source_evidence_sha256"] == r["source_evidence_sha256"],
                "Source identity or role mismatch",
            )
            if r["action"] == "HOLD":
                require(not r["owner_id"], "Held row carries owner")
                continue
            require(
                sid == r["whole_material_id"] and sid.startswith("CHEBI:"),
                "Unsupported whole-material namespace",
            )
            evidence = proofs[sid]
            encoded = json.dumps(
                evidence, sort_keys=True, separators=(",", ":"), ensure_ascii=False
            ).encode()
            require(
                hashlib.sha256(encoded).hexdigest() == r["material_proof_sha256"],
                "Proof bytes mismatch",
            )
            metadata = dict(
                db.execute(
                    "SELECT predicate,value FROM statements WHERE subject=? AND predicate IN ('rdfs:label','IAO:0000115')",
                    (sid,),
                )
            )
            require(
                metadata["rdfs:label"] == r["preferred_name"]
                and hashlib.sha256(metadata["IAO:0000115"].encode()).hexdigest()
                == r["authority_definition_sha256"],
                "Ontology scope mismatch",
            )
            require(
                evidence["direct_name_terms"] == [sid] and evidence["chemical_ancestor"],
                "Source correspondence failed",
            )
            require(
                all(
                    evidence[key] == 0
                    for key in (
                        "other_structure_count",
                        "shared_cas_count",
                        "first_tranche_shared_alias_count",
                        "shared_authority_aliases",
                    )
                ),
                "Authority overlap",
            )
            if r["action"] == "EXISTING_AT_DECLARED_SCOPE":
                owner = owners[r["owner_id"]]
                require(
                    owner["current_exact_ontology_id"] == sid
                    and owner["record_sha256"] == r["owner_record_sha256"]
                    and evidence["native_owners"] == [r["owner_id"]],
                    "Current physical owner mismatch",
                )
            else:
                require(
                    r["action"] == "PROPOSE_AT_DECLARED_SCOPE"
                    and not r["owner_id"]
                    and not evidence["native_owners"]
                    and not evidence["old_reference_count"],
                    "New material conflicts with present or earlier owner",
                )
            scopes[(r["action"], r["identity_scope"])] += 1
            if r["identity_scope"] == "chemical_class":
                require(evidence["known_children"] > 0, "No specific chemical children")
                if evidence["fixed_inchi_readback"]:
                    class_with_fixed_readback.append(sid)
    receipt = {
        "first_count": 15555 - len(check),
        "residual_count": len(check),
        "positive_count": len(proofs),
        "original_namespace": {
            "CHEBI": sum(s.startswith("CHEBI:") for s in check),
            "rheav:Compound": sum(
                r["whole_material_id"].startswith("rheav:Compound_") for r in records
            ),
        },
        "manifest_sha256": summary["manifest_sha256"],
        "proofs_sha256": summary["positive_proofs_sha256"],
        "summary_sha256": file_hash(folder / "summary.json"),
        "proposals": {"/".join(k): v for k, v in sorted(scopes.items())},
        "chemical_classes_with_consistent_fixed_structure": sorted(class_with_fixed_readback),
        "donor": DONOR,
        "native_owners": len(owners),
        "canary_sha256": file_hash(args.canary / "residual.tsv"),
    }
    with args.out.open("x") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")
    require(json.loads(args.out.read_bytes()) == receipt, "Final check receipt changed")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "canary", "chebi", "repo", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    main(parser.parse_args())
