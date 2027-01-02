# ruff: noqa: E402 -- the canary selects the checked-out native modules.
"""Apply the reviewed scalar substrate forms after the one-owner canary, 2026-12-08.

The native transaction and serializer operate only on the specified dependent
Git baseline. Input archives remain read-only. Outputs are candidate records,
the candidate aggregate/ledger/SSSOM, and a private reproduction receipt.
"""

import argparse
import csv
import io
import json
import sqlite3
import subprocess
import tarfile
import unicodedata
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import intake_defined_assay_substrate as native

from mediaingredientmech.curate.curation_event import record_curation_event
from mediaingredientmech.stable_ids import (
    allocate_ids,
    dump_registry,
    load_registry,
    validate_history,
    validate_records,
)

ALKANES = (
    ("CHEBI:32934", "tricosane", 337, "FIGVVZUWCLSUEI-UHFFFAOYSA-N", "C23H48", "638-67-5"),
    ("CHEBI:32936", "tetracosane", 333, "POOSGDOYLQNASK-UHFFFAOYSA-N", "C24H50", "646-31-1"),
    ("CHEBI:32938", "pentacosane", 329, "YKNWIILGEFFOPE-UHFFFAOYSA-N", "C25H52", "629-99-2"),
    ("CHEBI:32940", "hexacosane", 318, "HMSWAIKSFDFLKN-UHFFFAOYSA-N", "C26H54", "630-01-3"),
    ("CHEBI:32941", "heptacosane", 315, "BJQWYEJQWHSSCJ-UHFFFAOYSA-N", "C27H56", "593-49-7"),
    ("CHEBI:32943", "octacosane", 326, "ZYURHZPYMFLWSH-UHFFFAOYSA-N", "C28H58", "630-02-4"),
)

CANARY = "020bf5288414b045ff85ec7a1780827262aad1b4"
DECEMBER = "7882f6ca6648c7da97f1a92ca92b035a84f9e9b0e6230106e7f979edf1a57f8e"
MADIN = "38398c131d4b0918103a6c7e63e09ba740f6c1d140127a2a4695d3f169f6c784"
# Each scope was checked separately. Source position is zero-based for BacDive,
# and the Madin scalar table uses its physical line, including the header.
CASES = (
    (
        "CHEBI:16133",
        "cyclopentanol",
        11,
        "XCIXKGXIYUWCLL-UHFFFAOYSA-N",
        "C5H10O",
        "The existing composite MIM:0000794 lists this chemical as a component.",
    ),
    (
        "CHEBI:16464",
        "salicyl alcohol",
        1130,
        "CQRYARSYNCAZFO-UHFFFAOYSA-N",
        "C7H8O2",
        "The 2-hydroxybenzyl alcohol differs from the para positional isomer MIM:0001966.",
    ),
    (
        "CHEBI:17378",
        "D-glyceraldehyde",
        455,
        "MNQZXJOMYWMBOU-VKHMYHEASA-N",
        "C3H6O3",
        "The source specifies the D enantiomer. MIM:0000892 owns the racemate. Two CAS xrefs are left unassigned.",
    ),
    (
        "CHEBI:32488",
        "sedoheptulosan",
        497,
        "GKUQBELMWYQKKJ-BNWJMWRWSA-N",
        "C7H12O6",
        "The source and ChEBI identify the same anhydro sugar.",
    ),
    (
        "CHEBI:37656",
        "methyl beta-D-mannoside",
        1110,
        "HOVAGTYPODGVJG-ULQPCXBYSA-N",
        "C7H14O6",
        "The source specifies the beta anomer. MIM:0001650 owns the alpha anomer.",
    ),
    (
        "CHEBI:63153",
        "N-acetyl-D-mannosamine",
        499,
        "OVRNDRQMDRJTHS-ZTVVOAFPSA-N",
        "C8H15NO6",
        "The source explicitly identifies the D-configured concept with unspecified anomer. MIM:0001747 owns the beta child CHEBI:63154.",
    ),
    (
        "CHEBI:86903",
        "methyl p-anisate",
        634,
        "DDIZAANNODHTRB-UHFFFAOYSA-N",
        "C9H10O3",
        "The source and ChEBI identify the para methoxybenzoic acid methyl ester.",
    ),
)
COMPONENT_ARCHIVES = {
    "data/ingredients/mapped/CyclopentanolCO2.yaml",
    "mappings/microbedecoder_residual_research_decomposition.tsv",
    "mappings/record_research_validation.tsv",
    "reports/semantic_review_20260921/kgx_assertions.tsv",
    "reports/semantic_review_20260921/kgx_nodes.tsv",
    "reports/sssom_completion_20260921/mapping_review/concern_cohorts.json",
    "reports/sssom_completion_20260921/mapping_review/open-record-review-evidence.json",
    "reports/yaml_record_review/CyclopentanolCO2.md",
}
ALL_CASES = CASES + tuple(
    (
        term,
        label,
        index,
        key,
        formula,
        "The catalog names the individual straight-chain alkane as a degradation-test substrate. No test result is inferred.",
    )
    for term, label, index, key, formula, _ in ALKANES
)
ALKANE_CAS = {term: cas for term, _, _, _, _, cas in ALKANES}


def normalized(label):
    return " ".join(
        unicodedata.normalize("NFKC", label)
        .casefold()
        .replace("α", "alpha")
        .replace("β", "beta")
        .split()
    )


def archive_hits(ref, terms):
    p = subprocess.run(
        [
            "git",
            "grep",
            "-I",
            "-z",
            "-w",
            "-o",
            "-i",
            "-F",
            "-f",
            "-",
            ref,
            "--",
            "data/ingredients",
            "data/ids",
            "mappings",
            "reports",
            "history",
        ],
        cwd=native.ROOT,
        input="\n".join(sorted(terms)).encode(),
        capture_output=True,
    )
    native.require(p.returncode in {0, 1}, p.stderr.decode())
    results = {}
    for line in p.stdout.decode().splitlines():
        member, value = line.split("\0")
        results.setdefault(value.casefold(), set()).add(member.removeprefix(ref + ":"))
    return results


def authority(db, term):
    facts = {}
    for predicate, value in db.execute(
        "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?", (term,)
    ):
        facts.setdefault(predicate, set()).add(value)
    return facts


def strong_ids(term, facts):
    xrefs = facts.get("oio:hasDbXref", set())
    cas = {v for v in xrefs if v.startswith("cas:")}
    return {
        term,
        *(v for v in xrefs if not v.startswith(("pubmed:", "wikipedia."))),
        *facts.get("oio:hasAlternativeId", []),
        *cas,
        *(v[4:] for v in cas),
        *facts["chemrof:inchi_key_string"],
    }


def published_owners():
    """Use exact older Git blobs for the complete public owner/alias lookup."""
    scoped = native.git(
        "archive", native.PUBLIC, "data/ingredients/mapped", "data/ingredients/unmapped"
    )
    with tarfile.open(fileobj=io.BytesIO(scoped)) as bundle:
        return {
            member.name: native.document(bundle.extractfile(member).read())
            for member in bundle
            if member.isfile() and Path(member.name).suffix == ".yaml"
        }


def identity_review(case, facts, owners, release_rows, archive_inventory):
    term, label, _, key, formula, _ = case
    native.require(
        facts["rdfs:label"] == {label}
        and facts["chemrof:inchi_key_string"] == {key}
        and facts["chemrof:charge"] == {"0"}
        and facts["chemrof:generalized_empirical_formula"] == {formula},
        f"authority structure differs for {term}",
    )
    cas = {v for v in facts["oio:hasDbXref"] if v.startswith("cas:")}
    identifiers = {term, *facts.get("oio:hasAlternativeId", []), *cas}
    if term in ALKANE_CAS:
        native.require(cas == {"cas:" + ALKANE_CAS[term]}, "reviewed alkane CAS number differs")
    scope = strong_ids(term, facts)
    native.require(
        not any(
            r["object_id"].casefold() in {v.casefold() for v in identifiers} for r in release_rows
        ),
        f"published assertion requires review for {term}",
    )
    names = {normalized(t) for t in {label, *facts.get("oio:hasExactSynonym", [])}}
    related = {normalized(t) for t in facts.get("oio:hasRelatedSynonym", [])}
    for owner in owners.values():
        existing = {
            normalized(owner["preferred_term"]),
            *(
                normalized(s["synonym_text"])
                for s in owner.get("synonyms") or []
                if s.get("synonym_text")
            ),
        }
        native.require(
            not names.intersection(existing), f"owned name for {term}: {owner['mim_id']}"
        )
        hit = existing & related
        if term == "CHEBI:17378" and owner["mim_id"] == "MIM:0000892":
            hit.discard("glyceraldehyde")
        native.require(not hit, f"related name for {term}: {owner['mim_id']} {sorted(hit)}")
    archives = {}
    for ref in (native.BASE, native.PUBLIC):
        hits = set().union(*(archive_inventory[ref].get(v.casefold(), set()) for v in scope))
        if term == "CHEBI:16133":
            native.require(
                hits <= COMPONENT_ARCHIVES,
                f"unreviewed cyclopentanol archive members: {hits - COMPONENT_ARCHIVES}",
            )
        else:
            native.require(not hits, f"archived external identifier for {term}: {sorted(hits)}")
        archives[ref] = sorted(hits)
    return {
        "chemical_identifiers": sorted(identifiers),
        "exact_names": sorted(names),
        "related_names_checked": sorted(related),
        "archived_source_members": archives,
    }


def case_record(case, when, catalog, madin):
    term, label, index, key, formula, boundary = case
    if term == "CHEBI:16133":
        row = list(csv.DictReader(io.StringIO(madin.decode()), delimiter="\t"))[index - 2]
        native.require(
            row
            == {
                "producer": "Madin et al.",
                "role": "carbon_source",
                "source_id": term,
                "label": label,
                "target_id": term,
            },
            "Madin typed member differs",
        )
        source = "Madin_et_al"
        locator = f"Madin/METPO:2000006 material vocabulary, scalar line {index} (SHA-256 {MADIN})."
    else:
        row = catalog["metabolites"][index]
        tested_role = "degradation" if term in ALKANE_CAS else "carbon source"
        native.require(
            row["name"] == label
            and row["chebi_id"] == [term.split(":")[1]]
            and row["pubchem_cid"] == []
            and row["pubchem_name"] == []
            and row["chebi_name"] == []
            and len(row["utilization_count"]) == 1
            and row["utilization_count"][0] > 0
            and tested_role in row["utilization_test_types"],
            f"source identity/role differs for {term}",
        )
        source = "BacDive_assay_catalog"
        locator = (
            f"BacDive assay_kits_simple.json /metabolites/{index} (SHA-256 {native.SOURCE_SHA})."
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
                    "notes": f"{locator} Source label and ID agree with the ChEBI structure, InChIKey {key}. {boundary}",
                }
            ],
        },
        "chemical_properties": {"molecular_formula": formula},
    }
    record_curation_event(
        record,
        curator="codex_defined_substrate_intake",
        action="CREATED_FROM_SUBSTRATE_VOCABULARY",
        changes=f"Created the source-defined material concept. {boundary}",
        new_status="MAPPED",
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    return record, source


def publish(
    plans, owners, current, when, baseline, review, approved, claw_path, *, attribution=None
):
    """Allocate checked record plans under the native lease and verify staged and written bytes."""
    native.require(
        not attribution or attribution.keys() <= plans.keys(), "unknown mapping attribution owner"
    )
    date = when[:10]
    statuses = {v[0]["mapping_status"] for v in plans.values()}
    native.require(
        len(statuses) == 1 and statuses <= {"MAPPED", "UNMAPPED"},
        "single collection status required",
    )
    status = statuses.pop()
    native.require(
        all(p.parent == Path("data/ingredients") / status.lower() for p in plans),
        "target directory disagrees with collection status",
    )
    collection = native.AGGREGATE.with_name(status.lower() + "_ingredients.yaml")
    original = {
        p: (native.ROOT / p).read_bytes()
        for p in [native.REGISTRY_PATH, native.LIFECYCLE_PATH, collection, native.SSSOM]
    }
    for p, raw in original.items():
        native.require(raw == native.git("show", f"{baseline}:{p}"), f"changed input {p}")
    claw = native.ReviewedClaw(str(claw_path.resolve()))
    with (
        claw.modules["locks"]
        .LockManager()
        .lock("mediaingredientmech", "private reviewed substrate vocabulary", timeout=240)
    ):
        native.require(
            native.git("rev-parse", "HEAD").decode().strip() == baseline
            and load_registry(native.ROOT) == current
            and not native.git("status", "--short", "--", "data", "mappings"),
            "input changed under native lease",
        )
        by_name = {p.as_posix(): v[0] for p, v in plans.items()}
        plan = allocate_ids(current, by_name, minted_on=date)
        outputs, additions = {}, []
        sssom = original[native.SSSOM]
        for path, (record, source) in sorted(plans.items()):
            record["mim_id"] = plan.assignments[path.as_posix()]
            outputs[path] = native.serialized(record, native.SCHEMA, "IngredientRecord")
            additions.append(record)
            if status == "MAPPED":
                sssom = native.assay_sssom(
                    sssom,
                    record,
                    date,
                    source=source,
                    attribution=(attribution or {}).get(path),
                    comment="The source chemical identifier and ChEBI structure agree with the specified material.",
                )
            else:
                native.require(
                    "ontology_mapping" not in record, "external assertion on an unmapped ingredient"
                )
        validate_records(plan.registry, owners | by_name)
        outputs.update(
            {
                collection: native.aggregate_with(
                    original[collection], additions, when, status=status
                ),
                native.REGISTRY_PATH: dump_registry(plan.registry),
            }
        )
        if status == "MAPPED":
            outputs[native.SSSOM] = sssom
        native.require(
            outputs[native.REGISTRY_PATH].startswith(original[native.REGISTRY_PATH]),
            "registry prefix changed",
        )

        def verify(path, text):
            native.require(
                text.encode() == outputs[path.relative_to(native.ROOT)], "staged bytes differ"
            )

        transaction = claw.modules["transaction"].ValidatedWriteTransaction(
            native.ROOT,
            validator=verify,
            journal_dir=native.ROOT / ".temp/defined-substrate-intake/batch-journals",
        )
        for fn, raw in outputs.items():
            transaction.stage(fn, raw.decode())
        transaction.commit(apply=False)
        digests = {str(fn): native.sha(raw) for fn, raw in outputs.items()}
        if approved:
            native.require(
                approved["state"] == "dry_run_only"
                and approved["draft_sha256"] == digests
                and approved["screening"] == review,
                "different dry-run evidence/products",
            )
            native.require(
                all((native.ROOT / fn).read_bytes() == raw for fn, raw in original.items())
                and all(not (native.ROOT / fn).exists() for fn in plans),
                "preimage changed",
            )
            transaction.commit(apply=True)
            native.require(
                all((native.ROOT / fn).read_bytes() == raw for fn, raw in outputs.items())
                and (native.ROOT / native.LIFECYCLE_PATH).read_bytes()
                == original[native.LIFECYCLE_PATH]
                and (native.ROOT / native.SSSOM).read_bytes() == sssom,
                "readback",
            )
            validate_history(native.ROOT, native.BASE)
    return claw, digests, additions, len(plan.registry.entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalog", "madin", "chebi", "release", "claw", "receipt"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--accept-dry-run", type=Path)
    args = parser.parse_args()
    approved = json.loads(args.accept_dry_run.read_bytes()) if args.accept_dry_run else None
    native.require(not args.receipt.exists(), "receipt exists")
    native.require(
        native.git("rev-parse", "HEAD").decode().strip() == CANARY
        and not native.git("status", "--short", "--", "data", "mappings"),
        "wrong/changed candidate baseline",
    )
    for path, digest in [
        (args.catalog, native.SOURCE_SHA),
        (args.chebi, native.CHEBI_SHA),
        (args.madin, MADIN),
        (args.release, DECEMBER),
    ]:
        native.require(native.file_sha(path) == digest, f"source pin changed for {path.name}")
    catalog = json.loads(args.catalog.read_bytes())
    madin = args.madin.read_bytes()
    with zipfile.ZipFile(args.release) as archive:
        decisions = list(
            csv.DictReader(
                io.StringIO(archive.read("registry/mapping-decisions.tsv").decode()), delimiter="\t"
            )
        )
    owners = native.read_owners()
    old_owners = published_owners()
    native.require(len(old_owners) == 2956, "incomplete public owner inventory")
    all_owners = {**{"public/" + k: v for k, v in old_owners.items()}, **owners}
    current = load_registry(native.ROOT)
    validate_records(current, owners)
    when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
    plans, review = {}, {}
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        all_facts = {case[0]: authority(db, case[0]) for case in ALL_CASES}
        keys = set().union(*(strong_ids(t, facts) for t, facts in all_facts.items()))
        inventory = {ref: archive_hits(ref, keys) for ref in (native.PUBLIC, native.BASE)}
        for case in ALL_CASES:
            facts = identity_review(case, all_facts[case[0]], all_owners, decisions, inventory)
            record, source = case_record(case, when, catalog, madin)
            path = Path("data/ingredients/mapped") / (
                native.sanitize_filename(record["preferred_term"]) + ".yaml"
            )
            native.require(
                not (native.ROOT / path).exists() and path not in plans,
                "occupied or ambiguous path",
            )
            plans[path] = (record, source)
            review[case[0]] = facts
    claw, digests, additions, count = publish(
        plans, owners, current, when, CANARY, review, approved, args.claw
    )
    result = {
        "state": "dependent_native_draft" if approved else "dry_run_only",
        "timestamp": when,
        "baseline": CANARY,
        "dependency": native.BASE,
        "claw_head": claw.head,
        "claw_sha256": {p: native.sha(f.content) for p, f in claw.files.items()},
        "source_catalog_sha256": native.SOURCE_SHA,
        "madin_scalar_sha256": MADIN,
        "authority_sha256": native.CHEBI_SHA,
        "december_archive_sha256": DECEMBER,
        "screening": review,
        "draft_sha256": digests,
        "new_owners": {r["mim_id"]: r["identifier"] for r in additions},
        "registry_count": count,
        "source_binding_edges": 0,
        "new_public_release_assertions": 0,
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    with args.receipt.open("x") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(result["state"], result["new_owners"])


if __name__ == "__main__":
    main()
