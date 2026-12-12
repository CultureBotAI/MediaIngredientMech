"""Rhea material-scope review, 2026-12-07. Verify two incumbent owners and a source-defined polymer.

Read chemical-identifier/mapping fields, original material-only source evidence and
annotated chemical classes. Write only case-level identifiers, hash evidence and scope.
"""

import argparse
import csv
import hashlib
import json
import sqlite3
from pathlib import Path

import yaml
from rdkit import Chem
from rhea_chemical_authority import (
    PENDING,
    PUBLIC,
    REGISTERED_73,
    git,
    historical_tokens,
    native_index,
    ref,
)
from shortlist_defined_kgm_materials import compact

DONOR = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
CLASS_DONOR = "a8a8d15c36d1f28bf566c5fa1b9d2737fe90267b"
DSMZ = "2d542a71e0fd34309c1345ac48e134a20f0b177e"
CHEBI = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
POLYMERS = "744e4bb70f13235513af5afd1d05833587eb0a9ab5508e4a8401f563ce682f29"
OPAQUE = "e9bc69c4bd20da3de5317a6235151185c584f49e295d50295a16b516499b8fa0"
FIRST = "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be"
VOCAB = "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e"


def verify(check, description):
    if not check:
        raise ValueError(description)


def sha(value):
    return hashlib.sha256(value.encode() if isinstance(value, str) else value).hexdigest()


def pin(file, expected):
    with file.open("rb") as f:
        verify(hashlib.file_digest(f, "sha256").hexdigest() == expected, str(file) + " hash")


def native(repo, revision, name):
    raw = git(repo, "show", revision + ":data/ingredients/mapped/" + name + ".yaml")
    return yaml.safe_load(raw), sha(raw)


def run(a):
    folder = a.run / "rhea-reaction-only"
    for f, h in (
        (folder / "polymer-index-full.json", POLYMERS),
        (folder / "opaque-full.json", OPAQUE),
        (folder / "final/manifest.tsv", FIRST),
        (a.run / "source-inputs/other.tsv", VOCAB),
        (a.chebi, CHEBI),
    ):
        pin(f, h)
    props = {
        "molecular_formula": "chemrof:generalized_empirical_formula",
        "smiles": "chemrof:smiles_string",
        "inchi": "chemrof:inchi_string",
    }
    checks = {}
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for name, oid, cid in (
            ("Beta-D-galactoside", "MIM:0000472", "CHEBI:28034"),
            ("Sterol", "MIM:0002390", "CHEBI:15889"),
        ):
            r, pin_value = native(a.repo, a.donor, name)
            verify(
                r["mim_id"] == oid and r["ontology_mapping"]["ontology_id"] == cid,
                "Physical incumbent changed",
            )
            chemical = r["chemical_properties"]
            verify(
                set(chemical) - {"molecular_weight", "retrieval_date", "data_source"}
                == (
                    {"molecular_formula", "smiles"} if name == "Beta-D-galactoside" else set(props)
                ),
                "Unexpected incumbent field",
            )
            decisions = {}
            for k, v in chemical.items():
                if k in {"retrieval_date", "data_source"}:
                    decisions[k] = {
                        "native_value_sha256": sha(str(v)),
                        "field_scope": "provenance_metadata",
                    }
                    continue
                facts = [
                    t[0]
                    for t in db.execute(
                        "SELECT value FROM statements WHERE subject=? AND predicate=?",
                        (cid, "chemrof:mass" if k == "molecular_weight" else props[k]),
                    )
                ]
                if k == "molecular_formula":
                    compatible = v.endswith("R") and facts == [v]
                elif k == "smiles":
                    molecule = Chem.MolFromSmiles(v)
                    compatible = (
                        molecule is not None
                        and sum(atom.GetAtomicNum() == 0 for atom in molecule.GetAtoms()) == 1
                        and facts == [v]
                    )
                elif k == "molecular_weight":
                    verify(str(v) in facts, "Historical scalar mass differs from frozen chemistry")
                    compatible = False
                else:
                    verify(
                        Chem.MolFromInchi(v) is not None and not facts,
                        "Historical fixed InChI scope changed",
                    )
                    compatible = False
                decisions[k] = {
                    "native_value_sha256": sha(str(v)),
                    "matches_current_frozen_field": facts == [str(v)],
                    "class_generic": compatible,
                }
            status = (
                "EXISTING_CLASS_CATEGORY_ONLY"
                if all(v["class_generic"] for v in decisions.values() if "class_generic" in v)
                else "HOLD_EXISTING_CLASS_UPDATE"
            )
            checks[oid] = {
                "source_material": cid,
                "owner_sha256": pin_value,
                "fields": decisions,
                "disposition": status,
            }

        select = next(
            r
            for r in json.loads((folder / "polymer-index-full.json").read_bytes())["cases"]
            if r["source_material_id"] == "rheav:Compound_14707"
        )
        sid = select["original_source_key"]
        verify(
            select["whole_provider_label"] == "linear maltodextrin"
            and select["compounds_with_same_name"] == 1
            and select["polymerization_index"] == "n",
            "Changed whole-name scope or variable polymer index",
        )
        verify(
            select["whole_name_sha256"] == sha(select["whole_provider_label"])
            and sid
            == "KGMVOCABv1:" + sha("rhea_mappings\0endpoint\0" + select["source_material_id"]),
            "Source key derivation changed",
        )
        related = [
            r
            for r in json.loads((folder / "opaque-full.json").read_bytes())["cases"]
            if "CHEBI:18398" in r["relationships"].get("rheav:underlyingChebi", [])
        ]
        verify(
            len(related) == 1
            and related[0]["source_key"] == sid
            and related[0]["relationships"] == {"rheav:underlyingChebi": ["CHEBI:18398"]},
            "Whole-vs-underlying scope changed",
        )
        with (folder / "final/manifest.tsv").open() as f:
            orig = next(r for r in csv.DictReader(f, delimiter="\t") if r["source_id"] == sid)
        with (a.run / "source-inputs/other.tsv").open() as f:
            role = [r for r in csv.DictReader(f, delimiter="\t") if r["source_id"] == sid]
        verify(
            len(role) == 1
            and role[0]["producer"] == "Rhea"
            and role[0]["role"] == "reaction_input"
            and not role[0]["target_id"],
            "Unproven original role",
        )
        broader, broader_sha = native(a.repo, a.donor, "Maltodextrin")
        verify(
            broader["mim_id"] == "MIM:0001588"
            and broader["ontology_mapping"]["ontology_id"] == "CHEBI:25140",
            "Broader material changed",
        )
        term = "CHEBI:18398"
        auth = {}
        for p, v in db.execute(
            "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?", (term,)
        ):
            auth.setdefault(p, set()).add(v)
        verify(
            auth["rdfs:label"] == {select["whole_provider_label"]}
            and "CHEBI:25140" in auth["rdfs:subClassOf"]
            and len(auth["IAO:0000115"]) == 1
            and not auth.get("IAO:0100001")
            and not auth.get("owl:deprecated"),
            "Frozen class scope changed",
        )
        verify(
            "(C6H10O5)n" in next(iter(auth["chemrof:generalized_empirical_formula"]))
            and "linear chain" in next(iter(auth["IAO:0000115"])),
            "Variable-chain material scope changed",
        )
        related_alt = auth.get("oio:hasRelatedSynonym", set())
        verify(
            {v.casefold() for v in related_alt} == {"maltodextrin", "linear maltodextrin"},
            "Untested nomenclature variant",
        )
        handles = {
            ref(c) for c in {term} | auth["oio:hasAlternativeId"] | auth.get("oio:hasDbXref", set())
        }
        verify(not auth.get("oio:hasExactSynonym"), "Additional exact names require review")

    owners, index, _, registry = native_index(
        a.repo, a.donor, 9436 if a.donor == CLASS_DONOR else 8818
    )
    refs = set().union(*(index["ref", h] for h in handles), index["name", "linear maltodextrin"])
    archive, rejected, prior_names, scope = historical_tokens(
        a.repo,
        (PUBLIC, PENDING, REGISTERED_73, DSMZ, DONOR, a.donor),
        handles,
        {"linear maltodextrin"},
    )
    archive_hits = set().union(*(archive.get(h, set()) for h in handles))
    verify(
        not refs
        and not archive_hits
        and not prior_names["linear maltodextrin"]
        and not any(rejected[h] for h in handles),
        "Current or earlier owner/registry claim requires independent resolution",
    )
    polymer = {
        "whole_material_id": select["source_material_id"],
        "source_id": sid,
        "label": select["whole_provider_label"],
        "provider_role": "reaction_input",
        "granularity": "source-defined linear polymer class, variable degree of polymerization n",
        "role_sha256": orig["source_evidence_sha256"],
        "source_name_sha256": select["whole_name_sha256"],
        "polymer_index_sha256": select["polymerization_index_sha256"],
        "recommendation": "PROPOSE_UNMAPPED_SOURCE_DEFINED_CLASS",
        "external_exact_mappings": [],
        "related_authority_id": term,
        "related_predicate": "rheav:underlyingChebi",
        "authority_definition_sha256": sha(next(iter(auth["IAO:0000115"]))),
        "alternate_authority_ids": sorted(auth["oio:hasAlternativeId"]),
        "broader_owner": broader["mim_id"],
        "broader_owner_sha256": broader_sha,
        "broader_ontology_id": "CHEBI:25140",
        "original_sources_with_same_name": 1,
        "native_exact_owner_hits": sorted(refs),
        "history_reference_hits": len(archive_hits),
        "native_record_count": len(owners),
        "native_registry_sha256": registry,
        "history_scope": scope,
        "excluded_properties": [
            "individual InChI",
            "individual SMILES",
            "individual formula",
            "fixed chain length",
        ],
        "limitation": "The source's ChEBI relationship denotes an underlying class. A source-local owner can represent the independently supplied whole name and variable-chain scope. A formal external mapping requires a separate judgment.",
    }
    out = {
        "donor": a.donor,
        "frozen_chemical_authority_sha256": CHEBI,
        "source_role_table_sha256": VOCAB,
        "provider_index_sha256": POLYMERS,
        "original_compound_links_sha256": OPAQUE,
        "prior_census_sha256": FIRST,
        "existing_native_class_checks": checks,
        "source_local_candidate": polymer,
    }
    with a.out.open("x") as f:
        json.dump(out, f, sort_keys=True, indent=2)
        f.write("\n")
    verify(json.loads(a.out.read_bytes()) == out, "Scope receipt did not persist")
    print(
        compact(
            {
                "source_local": polymer["recommendation"],
                "incumbents": {k: v["disposition"] for k, v in checks.items()},
                "receipt": sha(a.out.read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("repo", "chebi", "out", "run"):
        p.add_argument("--" + k, required=True, type=Path)
    p.add_argument("--donor", choices=(DONOR, CLASS_DONOR), default=DONOR)
    run(p.parse_args())
