"""Compare original BacDive material identities with registered MIM owners, #1638, 2026-12-07.

Use the reviewed material-only BacDive inventory, both native registries, frozen
ChEBI, and the December mapping dispositions. Write prospective source bindings
and a disposition for every source key; no prior or production decision changes.
"""

import argparse
import csv
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from check_mediadive_existing_owner_bindings import (
    CHEBI,
    DECISIONS,
    INPUTS,
    PENDING,
    PUBLIC,
    Authority,
    canonical,
    corpora,
    digest,
    git_bytes,
    norm,
    pin,
    projection,
    release_indexes,
    require,
    tsv,
)
from shortlist_defined_kgm_materials import fixed_form

VOCAB = "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
CATALOG = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
PUBCHEM = "f8428fe79ba3de3a150a4d554f30bbc93484d8cc26af6cb96c14a83ea76eff0e"
PROPOSAL = "propose_original_bacdive_material_link"


def source_identity(rows):
    original = [r for r in rows if r["role"].startswith("native_tested_")]
    if not original:
        return None, "no_original_typed_provider_term"
    ids = {r["target_id"] for r in original}
    names = {norm(r["label"]) for r in original}
    if len(ids) != 1 or not next(iter(ids)).startswith("CHEBI:") or len(names) != 1 or "" in names:
        return None, "missing_or_conflicting_original_name_or_chebi"
    return (names.pop(), ids.pop()), ""


def catalogue_identity(row, target, facts, compounds):
    ids = {"CHEBI:" + str(i).removeprefix("CHEBI:") for i in row["chebi_id"]}
    names = {norm(v) for v in row["chebi_name"] + row["pubchem_name"]}
    approved_names = {norm(v) for v in facts["rdfs:label"] | facts["oio:hasExactSynonym"]}
    if (
        ids != {target}
        or not names <= approved_names
        or not row["utilization_test_types"]
        or not any(row["utilization_count"])
    ):
        return False
    fields = {
        "InChI": "chemrof:inchi_string",
        "InChIKey": "chemrof:inchi_key_string",
        "MolecularFormula": "chemrof:generalized_empirical_formula",
    }
    for cid in row["pubchem_cid"]:
        prop = compounds.get(str(cid))
        if not prop or any({prop[key]} != facts[predicate] for key, predicate in fields.items()):
            return False
    return True


def check(args):
    source = args.run / "source-inputs/bacdive.tsv"
    pin(source, VOCAB)
    for file in ("coverage/material-coverage.tsv", "intake/owner-intake.tsv"):
        pin(args.run / file, INPUTS[file])
    pin(args.decisions, DECISIONS)
    pin(args.chebi, CHEBI)
    pin(args.catalog, CATALOG)
    pin(args.pubchem, PUBCHEM)
    catalogue = defaultdict(list)
    for position, item in enumerate(json.loads(args.catalog.read_bytes())["metabolites"]):
        catalogue[item["name"]].append((position, item))
    compounds = {
        str(r["CID"]): r
        for r in json.loads(args.pubchem.read_bytes())["PropertyTable"]["Properties"]
    }
    groups = defaultdict(list)
    for row in tsv(source.read_bytes()):
        require(row["producer"] == "bacdive", "Unexpected BacDive input row")
        groups[row["source_id"]].append(row)

    def subset(file):
        rows = [r for r in tsv((args.run / file).read_bytes()) if r["producer"] == "bacdive"]
        data = {r["source_id"]: r for r in rows}
        require(
            len(data) == len(rows) == len(groups) == 1118 and data.keys() == groups.keys(),
            "Incomplete BacDive source set",
        )
        return data

    coverage, intake = subset("coverage/material-coverage.tsv"), subset("intake/owner-intake.tsv")
    identities = {sid: source_identity(rows) for sid, rows in groups.items()}
    selected = [args.only_id] if args.only_id else sorted(groups)
    require(set(selected) <= groups.keys(), "Canary source ID absent")
    names = {data[0] for data, _ in identities.values() if data}
    targets = {data[1] for data, _ in identities.values() if data}
    source_targets = defaultdict(set)
    for rows in groups.values():
        for r in rows:
            if r["label"] and r["target_id"]:
                source_targets[norm(r["label"])].add(r["target_id"])
    records, indices, rejections, _ = corpora(args.mim)
    release, by_owner = release_indexes(tsv(args.decisions.read_bytes()))
    results = []
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        authority = Authority(db, names, targets, set())
        for sid in selected:
            row, cov = intake[sid], coverage[sid]
            action = row["intake_action"]
            identity, reason = identities[sid]
            result = {"source_id": sid, "scope": row["source_scope"], "prior_action": action}
            results.append(result)
            if action != "verify_existing_owner":
                result["outcome"] = action
                continue
            if reason:
                result["outcome"] = reason
                continue
            name, target = identity
            owners = json.loads(row["published_candidates"])
            if (
                len(owners) != 1
                or cov["source_decision"] != "open"
                or cov["prior_priority"]
                or cov["prior_reconciliation_required"] != "false"
                or json.loads(cov["withheld_mim_ids"])
                or json.loads(row["pending_owner_leads"])
                or source_targets[name] != {target}
                or set(json.loads(row["source_target_ids"])) != {target}
            ):
                result["outcome"] = "source_or_owner_disagreement"
                continue
            owner = owners[0]
            exact = [
                r
                for r in release[target]
                if r["disposition"] == "SUPPORTED" and r["predicate_id"] == "skos:exactMatch"
            ]
            if (
                len(exact) != 1
                or exact[0]["subject_id"] != owner
                or any(
                    r["disposition"] == "WITHHOLD" or r["subject_id"] != owner
                    for r in release[target]
                )
                or any(
                    r["object_id"].startswith("CHEBI:") and r["object_id"] != target
                    for r in by_owner[owner]
                )
                or (name, target.casefold()) in rejections
            ):
                result["outcome"] = "reviewed_exact_match_absent_or_conflicts"
                continue
            f = authority.facts(target)
            keys, inchis = f["chemrof:inchi_key_string"], f["chemrof:inchi_string"]
            if (
                authority.names[name] != {target}
                or authority.alt[target]
                or f["IAO:0100001"]
                or f["owl:deprecated"] - {"0", "false"}
                or len(keys) != 1
                or len(inchis) != 1
                or len(f["chemrof:smiles_string"]) != 1
                or authority.keys[next(iter(keys))] != {target}
                or fixed_form(f)
            ):
                result["outcome"] = "chemical_name_or_structure_needs_review"
                continue
            member = exact[0]["owner_record"]
            evidence = {}
            for rev in (PUBLIC, PENDING):
                r = records[rev].get(owner)
                if (
                    not r
                    or indices[rev][name] != {owner}
                    or name not in r["names"]
                    or r["state"] != "MAPPED"
                    or r["mapping_quality"] != "EXACT_MATCH"
                    or r["ontology_id"] != target
                    or indices[rev][target] != {owner}
                    or (r["inchi"] and r["inchi"] not in inchis)
                    or (
                        r["formula"]
                        and r["formula"] not in f["chemrof:generalized_empirical_formula"]
                    )
                ):
                    break
                raw = git_bytes(args.mim, rev, member)
                native = yaml.safe_load(raw)
                require(
                    native["mim_id"] == owner and projection(native) == r,
                    "Native and aggregate record differ",
                )
                evidence[rev] = digest(raw)
            if len(evidence) != 2:
                result["outcome"] = "native_identity_or_chemical_form_needs_review"
                continue
            require(
                evidence[PUBLIC] == exact[0]["owner_record_sha256"], "Release native owner changed"
            )
            labels = {r["label"] for r in groups[sid] if r["role"].startswith("native_tested_")}
            matches = [pair for label in labels for pair in catalogue[label]]
            if len(matches) != 1 or not catalogue_identity(matches[0][1], target, f, compounds):
                result["outcome"] = "original_catalogue_or_secondary_identifier_needs_review"
                continue
            position, original = matches[0]
            result.update(
                outcome=PROPOSAL,
                original_catalogue_position=position,
                original_catalogue_identity_sha256=digest(
                    canonical(
                        {
                            field: original[field]
                            for field in (
                                "name",
                                "chebi_id",
                                "chebi_name",
                                "pubchem_name",
                                "pubchem_cid",
                            )
                        }
                    )
                ),
                corroborated_original_cids=original["pubchem_cid"],
                mim_id=owner,
                chebi_id=target,
                owner_digests=evidence,
                source_material_rows_sha256=digest(
                    canonical(sorted(groups[sid], key=lambda item: tuple(item.values())))
                ),
                disposition_sha256=exact[0]["row_sha256"],
            )
    counts = Counter(r["outcome"] for r in results)
    if args.canary:
        reference = json.loads((args.canary / "outcomes.json").read_bytes())
        require(len(reference) == 1 and reference[0] in results, "Canary differs")
    args.out.mkdir(parents=True, exist_ok=False)
    all_out = args.out / "outcomes.json"
    all_out.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    bindings = args.out / "proposed-bindings.tsv"
    with bindings.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(["source_id", "mim_id", "chebi_id", "evidence_sha256"])
        writer.writerows(
            (r["source_id"], r["mim_id"], r["chebi_id"], digest(canonical(r)))
            for r in results
            if r["outcome"] == PROPOSAL
        )
    require(
        json.loads(all_out.read_bytes()) == results
        and len(tsv(bindings.read_bytes())) == counts[PROPOSAL],
        "Readback failed",
    )
    summary = {
        "outcomes": counts,
        "source_keys": len(results),
        "prior_source_links_changed": 0,
        "vocab_sha256": VOCAB,
        "release_sha256": DECISIONS,
        "chebi_sha256": CHEBI,
        "bacdive_catalog_sha256": CATALOG,
        "pubchem_sha256": PUBCHEM,
        "inputs": {
            k: INPUTS[k] for k in ("coverage/material-coverage.tsv", "intake/owner-intake.tsv")
        },
        "written_sha256": {p.name: digest(p.read_bytes()) for p in (bindings, all_out)},
    }
    (args.out / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for field in ("run", "decisions", "chebi", "mim", "catalog", "pubchem", "out"):
        ap.add_argument("--" + field, type=Path, required=True)
    ap.add_argument("--only-id")
    ap.add_argument("--canary", type=Path)
    check(ap.parse_args())
