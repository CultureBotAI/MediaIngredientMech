# ruff: noqa: E402 -- native code is selected by the imported intake module.
"""Register independently reviewed ordinary source materials under the native MIM lease.

The December 2026 roster covers 84 specific proposals. The first application
adds a single reviewed owner. A second application requires its exact receipt
and verifies all subsequent plans against the same immutable review inputs.
"""

import argparse
import csv
import io
import json
import re
import sqlite3
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import intake_defined_assay_substrate as native
import intake_reviewed_substrate_forms as predecessor

from mediaingredientmech.curate.curation_event import record_curation_event
from mediaingredientmech.stable_ids import load_registry, validate_records

PARENT = "104eccc1518277a005736b16909e078937cb1872"
ROSTER = "e9c9dc1933c9981c4e4810b9a3298715044aec686f697ddaf6c05b83ac163e76"
QUALIFIED = "9f1b46f4b7e2c5401dbe82d3a9a65e566d84dabd07555b8849b38205213cba75"
SCALARS = "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
ROLES = frozenset(
    (
        "carbon source",
        "nitrogen source",
        "energy source",
        "sulfur source",
        "electron donor",
        "electron acceptor",
        "assimilation",
        "degradation",
        "fermentation",
        "oxidation",
        "reduction",
        "hydrolysis",
        "respiration",
        "growth",
    )
)
REPORT_DIR = native.ROOT / "reports/reviewed_substrate_intake_20261208"


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))


def decisions(roster, first, last):
    expected = [(i, row["chebi_id"]) for i, row in enumerate(roster, 1)]
    native.require(len({entry[1] for entry in expected}) == len(roster) == 84, "invalid roster")
    native.require(
        all(int(row["ordinal"]) == i for i, row in enumerate(roster, 1)), "roster positions differ"
    )
    native.require(len(first) == len(last) == 42, "both independently reviewed halves are required")
    rows = first + last
    native.require(
        [(r["ordinal"], r["chebi_id"]) for r in rows] == expected, "review scope differs"
    )
    for row in rows:
        native.require(
            row["decision"] in {"ADMIT", "HOLD", "EXCLUDE"} and row["reason"].strip(),
            "an explicit reason and disposition are required",
        )
        keys = {"ordinal", "chebi_id", "decision", "reason"}
        if row["decision"] == "ADMIT":
            keys.update({"source", "chemistry"})
        native.require(set(row) == keys, "review fields disagree with disposition")
    return rows


def scoped_source(review, catalog, scalars, native_names, exact, xrefs):
    term, s = review["chebi_id"], review["source"]
    label = s["label"]
    native.require(
        predecessor.normalized(label) in exact, f"source name differs from ChEBI for {term}"
    )
    if s["kind"] == "bacdive_catalog":
        i = s["position"]
        native.require(type(i) is int and 0 <= i < len(catalog), "invalid catalog position")
        row = catalog[i]
        native.require(
            row["name"] == label
            and row["chebi_id"] in ([term], [term[6:]])
            and s["role"] in ROLES & set(row["utilization_test_types"])
            and any(n > 0 for n in row["utilization_count"]),
            f"original substance, ID or role differs for {term}",
        )
        alt_names = set(row.get("chebi_name") or []) | set(row.get("pubchem_name") or [])
        native.require(
            all(predecessor.normalized(n) in exact for n in alt_names),
            f"conflicting original alternate label for {term}",
        )
        pubchem = {
            x.partition(":")[2]
            for x in xrefs
            if x.lower().startswith(("pubchem:", "pubchem.compound:"))
        }
        native.require(
            {str(cid) for cid in row.get("pubchem_cid") or []} <= pubchem,
            f"unconfirmed alternative PubChem identity for {term}",
        )
        native.require(
            (term, label) in native_names, f"uncorroborated provider substance for {term}"
        )
        return (
            "BacDive_assay_catalog",
            f"BacDive assay catalog /metabolites/{i}, SHA-256 {native.SOURCE_SHA}.",
        )
    i = s["line"]
    native.require(
        s["kind"] == "scalar"
        and s["table_sha256"] == SCALARS
        and type(i) is int
        and 2 <= i <= len(scalars) + 1,
        "invalid original material locator",
    )
    expected = {
        "producer": "bacdive",
        "role": "native_tested_utilization_substrate",
        "source_id": s["source_id"],
        "label": label,
        "target_id": term,
    }
    native.require(
        s["producer"] == expected["producer"]
        and s["role"] == expected["role"]
        and scalars[i - 2] == expected,
        f"native source material differs for {term}",
    )
    return (
        "BacDive_material_vocabulary",
        f"BacDive original scalar material vocabulary, line {i}, SHA-256 {SCALARS}.",
    )


def ingredient(review, facts, source, locator, when):
    term, chem = review["chebi_id"], review["chemistry"]
    label, key = chem["label"], chem["inchikey"]
    for predicate, field in (
        ("rdfs:label", "label"),
        ("chemrof:generalized_empirical_formula", "formula"),
        ("chemrof:inchi_key_string", "inchikey"),
        ("chemrof:charge", "charge"),
    ):
        native.require(facts[predicate] == {chem[field]}, f"{term} differs at {predicate}")
    native.require(bool(re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", key)), "invalid structure key")
    native.require(
        {c[4:] for c in facts.get("oio:hasDbXref", []) if c.startswith("cas:")} == set(chem["cas"])
        and len(chem["cas"]) <= 1,
        "CAS form requires reconciliation",
    )
    record = {
        "identifier": term,
        "preferred_term": label,
        "ingredient_type": "SINGLE_INGREDIENT",
        "mapping_status": "MAPPED",
        "ontology_mapping": {
            "ontology_id": term,
            "ontology_label": label,
            "ontology_source": "CHEBI",
            "mapping_quality": "EXACT_MATCH",
            "evidence": [
                {
                    "evidence_type": "DATABASE_MATCH",
                    "evidence_source": "DATABASE",
                    "source": "ChEBI and " + source,
                    "notes": f"{locator} The source identifies the material. ChEBI structure key {key}.",
                }
            ],
        },
        "chemical_properties": {"molecular_formula": chem["formula"]},
    }
    record_curation_event(
        record,
        curator="codex_defined_substrate_intake",
        action="CREATED_FROM_SUBSTRATE_VOCABULARY",
        changes="Registered the individually reviewed source material and its ChEBI identity.",
        new_status="MAPPED",
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    return record


def check_ownership(term, facts, names, prior_targets, archives):
    def norm(x):
        return predecessor.normalized(x)

    exact = {norm(x) for x in {*facts["rdfs:label"], *facts.get("oio:hasExactSynonym", [])}}
    related = {norm(x) for x in facts.get("oio:hasRelatedSynonym", [])}
    native.require(not (exact | related) & names, f"registered exact or related name for {term}")
    keys = {v.casefold() for v in predecessor.strong_ids(term, facts)}
    native.require(
        not keys & prior_targets, f"published supported or withheld identifier for {term}"
    )
    for ref, hits in archives.items():
        native.require(
            not keys.intersection(hits), f"prior archived identity evidence for {term} on {ref}"
        )
    return exact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalog", "chebi", "scalars", "qualified", "release", "claw", "receipt"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--phase", choices=("canary", "remaining"), required=True)
    parser.add_argument("--canary-receipt", type=Path)
    parser.add_argument("--accept-dry-run", type=Path)
    args = parser.parse_args()
    native.require(not args.receipt.exists(), "receipt path exists")
    paths = {key: REPORT_DIR / key for key in ("roster.tsv", "first-42.json", "last-42.json")}
    for path, expected in (
        (paths["roster.tsv"], ROSTER),
        (
            paths["first-42.json"],
            "1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99",
        ),
        (paths["last-42.json"], "3a2ba806cdf5bd51d44430ffd64eef35f84541598a1686eeceb2e183f0a76283"),
        (args.catalog, native.SOURCE_SHA),
        (args.chebi, native.CHEBI_SHA),
        (args.scalars, SCALARS),
        (args.qualified, QUALIFIED),
        (args.release, predecessor.DECEMBER),
    ):
        native.require(native.file_sha(path) == expected, f"input digest differs for {path.name}")
    review_pins = {name: native.file_sha(path) for name, path in paths.items()}
    roster = tsv(paths["roster.tsv"].read_bytes())
    all_rows = decisions(
        roster,
        json.loads(paths["first-42.json"].read_bytes()),
        json.loads(paths["last-42.json"].read_bytes()),
    )
    baseline = native.git("rev-parse", "HEAD").decode().strip()
    current, owners = load_registry(native.ROOT), native.read_owners()
    validate_records(current, owners)
    native.require(
        not native.git("status", "--short", "--", "data", "mappings"), "dirty input data"
    )
    first = all_rows[0]
    native.require(
        first["decision"] == "ADMIT" and first["chebi_id"] == "CHEBI:4640", "invalid canary"
    )
    if args.phase == "canary":
        native.require(
            baseline == PARENT and len(current.entries) == 3382 and not args.canary_receipt,
            "wrong canary parent",
        )
        chosen = [first]
    else:
        native.require(args.canary_receipt, "an applied canary is required")
        previous = json.loads(args.canary_receipt.read_bytes())
        native.require(
            native.git("rev-parse", "HEAD^").decode().strip() == PARENT
            and previous["phase"] == "canary"
            and previous["baseline"] == PARENT
            and previous["review_inputs"] == review_pins
            and previous["state"] == "dependent_native_draft"
            and previous["new_owners"]
            == {
                r["mim_id"]: r["identifier"]
                for r in owners.values()
                if r["identifier"] == first["chebi_id"]
            }
            and len(previous["new_owners"]) == 1
            and len(current.entries) == 3383,
            "wrong continuation lineage",
        )
        for path, digest in previous["draft_sha256"].items():
            native.require(
                native.sha(native.git("show", f"{baseline}:{path}")) == digest,
                "canary preimage changed",
            )
        chosen = [r for r in all_rows[1:] if r["decision"] == "ADMIT"]
    approved = json.loads(args.accept_dry_run.read_bytes()) if args.accept_dry_run else None
    when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
    scope = {
        "review_inputs": review_pins,
        "qualified_shortlist_sha256": QUALIFIED,
        "phase": args.phase,
        "baseline": baseline,
        "cases": [[r["ordinal"], r["chebi_id"]] for r in chosen],
    }
    if approved:
        native.require(
            all(approved.get(k) == v for k, v in scope.items()), "approved review scope differs"
        )
    native.require(chosen, "no eligible reviewed owners")
    qualified = {
        r["chebi_id"]
        for r in tsv(args.qualified.read_bytes())
        if r["best_evidence"]
        in {"provider_reported_test_material", "transformed_positive_material_endpoint"}
    }
    native.require(
        {r["chebi_id"] for r in chosen} <= qualified, "proposal lost its qualified evidence"
    )
    scalars = tsv(args.scalars.read_bytes())
    native_names = {
        (r["target_id"], r["label"])
        for r in scalars
        if r["producer"] == "bacdive"
        and r["role"].startswith("native_tested_")
        and not r["role"].endswith("_withheld")
    }
    catalog = json.loads(args.catalog.read_bytes())["metabolites"]
    old_owners = predecessor.published_owners()
    native.require(len(old_owners) == 2956, "incomplete published owners")
    names = {
        predecessor.normalized(v)
        for record in [*old_owners.values(), *owners.values()]
        for v in (
            record["preferred_term"],
            *(s["synonym_text"] for s in record.get("synonyms") or [] if s.get("synonym_text")),
        )
    }
    with zipfile.ZipFile(args.release) as archive:
        release_rows = tsv(archive.read("registry/mapping-decisions.tsv"))
    native.require(len(release_rows) == 3014, "incomplete December decisions")
    prior_targets = {r["object_id"].casefold() for r in release_rows}
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        facts = {r["chebi_id"]: predecessor.authority(db, r["chebi_id"]) for r in chosen}
    all_keys = set().union(*(predecessor.strong_ids(t, f) for t, f in facts.items()))
    archives = {
        ref: predecessor.archive_hits(ref, all_keys) for ref in (native.PUBLIC, native.BASE, PARENT)
    }
    plans, screening = {}, {}
    seen_identity = set()
    for row in chosen:
        term = row["chebi_id"]
        exact = check_ownership(term, facts[term], names, prior_targets, archives)
        identity = {
            term,
            row["chemistry"]["inchikey"],
            *facts[term].get("oio:hasAlternativeId", []),
            *("cas:" + v for v in row["chemistry"]["cas"]),
            *exact,
        }
        native.require(
            not seen_identity.intersection(identity), f"overlapping reviewed identity for {term}"
        )
        seen_identity.update(identity)
        source, locator = scoped_source(
            row, catalog, scalars, native_names, exact, facts[term].get("oio:hasDbXref", set())
        )
        record = ingredient(row, facts[term], source, locator, when)
        path = Path("data/ingredients/mapped") / (
            native.sanitize_filename(record["preferred_term"]) + ".yaml"
        )
        native.require(
            path not in plans and not (native.ROOT / path).exists(), "occupied owner path"
        )
        plans[path] = (record, source)
        screening[term] = row
    _, digests, additions, count = predecessor.publish(
        plans, owners, current, when, baseline, screening, approved, args.claw
    )
    result = {
        **scope,
        "state": "dependent_native_draft" if approved else "dry_run_only",
        "timestamp": when,
        "screening": screening,
        "draft_sha256": digests,
        "new_owners": {r["mim_id"]: r["identifier"] for r in additions},
        "registry_count": count,
        "source_binding_edges": 0,
        "new_public_release_assertions": 0,
    }
    with args.receipt.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(result["state"], count, len(additions))


if __name__ == "__main__":
    main()
