"""Stage a single reviewed, defined substrate on the dependent #1556 ledger, 2026-12-07.

Inputs are the native BacDive catalog, frozen ChEBI SQLite and two MIM
lineages. Outputs are the native owner, mapped aggregate, draft canonical row,
mint ledger and a private checksummed readback. No release or provider edge.
"""
# ruff: noqa: E402 -- the CLI must import the selected repository's native code.

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from bump_sssom_header import rewrite
from export_individual_records import PER_RECORD_AUTHORED_FIELDS, sanitize_filename

from mediaingredientmech.curate.curation_event import record_curation_event
from mediaingredientmech.curate.stable_id_adoption import Claw, serialized
from mediaingredientmech.sssom_grading import predicate_for
from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH,
    REGISTRY_PATH,
    allocate_ids,
    build_record_index,
    dump_registry,
    load_registry,
    validate_history,
    validate_records,
)
from mediaingredientmech.utils.object_source import object_source_for

BASE = "68bba8a68c79049e7602e4b10a12b1baf700d840"
PUBLIC = "865c13d8e6be03144d555babcc4e916ba98eef68"
MINT_SHA = "62f90624ca008e2ddc0c58270a50a9bc5af2eca84225d24483e7e333163299fd"
SOURCE_SHA = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
CHEBI_SHA = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"
CLAW_SHA = "5669421db46a6e6142479caecd761dc57928ac78"
SCHEMA = ROOT / "src/mediaingredientmech/schema/mediaingredientmech.yaml"
AGGREGATE = Path("data/curated/mapped_ingredients.yaml")
SSSOM = Path("mappings/ingredient_mappings.sssom.tsv")
CURIE = "CHEBI:30860"
LABEL = "methylmalonic acid"
LOCATOR = "/metabolites/268"
KEY = "ZIYVHBGGAOATLY-UHFFFAOYSA-N"
CAS = "516-05-2"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(value):
    return hashlib.sha256(value).hexdigest()


def file_sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def git(*args, cwd=ROOT):
    return subprocess.check_output(["git", *args], cwd=cwd)


class ReviewedClaw(Claw):
    """Bind the captured native transaction and lock imports to their reviewed Git bytes."""

    def load(self, name):
        # Claw captures all files before its first import. Check those frozen
        # bytes directly, before its native loader executes any of them.
        if not self.modules:
            require(self.head == CLAW_SHA, "wrong native Claw revision")
            for path, frozen in self.files.items():
                require(
                    frozen.content == git("show", f"{CLAW_SHA}:{path}", cwd=self.root),
                    f"captured Claw file differs from its reviewed Git blob: {path}",
                )
        return super().load(name)


def document(raw):
    return yaml.load(raw, Loader=yaml.CSafeLoader)


def source_evidence(catalog, chebi):
    raw = catalog.read_bytes()
    require(sha(raw) == SOURCE_SHA, "BacDive catalog digest changed")
    row = json.loads(raw)["metabolites"][268]
    require(row["name"] == LABEL and row["chebi_id"] == ["30860"], "source identity differs")
    require(
        "carbon source" in row["utilization_test_types"] and row["utilization_count"] == [9],
        "the reviewed substrate role differs",
    )
    require(file_sha(chebi) == CHEBI_SHA, "ChEBI snapshot digest changed")
    with sqlite3.connect(chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        rows = db.execute(
            "SELECT predicate,coalesce(value,object) FROM statements WHERE subject=?", (CURIE,)
        )
        facts = {}
        for predicate, value in rows:
            facts.setdefault(predicate, set()).add(value)
    require(
        facts["rdfs:label"] == {LABEL}
        and facts["chemrof:charge"] == {"0"}
        and facts["chemrof:inchi_key_string"] == {KEY}
        and facts["chemrof:generalized_empirical_formula"] == {"C4H6O4"}
        and f"cas:{CAS}" in facts["oio:hasDbXref"],
        "ChEBI chemical identity differs",
    )
    require(
        facts["oio:hasAlternativeId"] == {"CHEBI:42270", "CHEBI:6881", "CHEBI:25319"},
        "secondary identifiers changed",
    )
    terms = {
        LABEL,
        KEY,
        CAS,
        CURIE,
        *facts["oio:hasAlternativeId"],
        *facts["oio:hasExactSynonym"],
        *facts["oio:hasRelatedSynonym"],
    }
    terms.update(t for t in facts["oio:hasDbXref"] if not t.startswith("pubmed:"))
    return sorted(terms)


def check_archives(terms):
    # Preserve locants. 1,1-ethanedicarboxylic acid differs from the already
    # registered succinic-acid synonym 1,2-ethanedicarboxylic acid.
    for ref in (PUBLIC, BASE):
        result = subprocess.run(
            [
                "git",
                "grep",
                "-I",
                "-i",
                "-l",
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
            cwd=ROOT,
            input="\n".join(terms).encode(),
            capture_output=True,
        )
        require(
            result.returncode == 1,
            "prior owner, mapping or archived evidence requires inspection: "
            + result.stdout.decode()[:450]
            + result.stderr.decode()[:200],
        )


def read_owners():
    return {
        p.relative_to(ROOT).as_posix(): document(p.read_bytes())
        for group in ("mapped", "unmapped")
        for p in (ROOT / "data/ingredients" / group).glob("*.yaml")
    }


def as_record(when):
    record = {
        "identifier": CURIE,
        "preferred_term": LABEL,
        "ingredient_type": "SINGLE_INGREDIENT",
        "mapping_status": "MAPPED",
        "ontology_mapping": {
            "ontology_id": CURIE,
            "ontology_label": LABEL,
            "ontology_source": "CHEBI",
            "mapping_quality": "EXACT_MATCH",
            "evidence": [
                {
                    "evidence_type": "DATABASE_MATCH",
                    "evidence_source": "DATABASE",
                    "source": "BacDive assay catalog and ChEBI",
                    "notes": f"assay_kits_simple.json {LOCATOR} supplies this label and ChEBI ID. "
                    f"ChEBI records the neutral acid, CAS {CAS}, InChIKey {KEY}.",
                }
            ],
        },
        "chemical_properties": {"cas_rn": CAS, "molecular_formula": "C4H6O4"},
    }
    record_curation_event(
        record,
        curator="codex_defined_substrate_intake",
        action="CREATED_FROM_ASSAY_SUBSTRATE",
        changes=f"Created a record for the neutral acid. BacDive scalar {LOCATOR} lists a tested "
        "substrate. The catalog provides no medium membership or assay result for this record.",
        new_status="MAPPED",
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    return record


def new_sssom(
    original,
    record,
    date,
    *,
    sources,
    curator,
    mapping_justification,
    validation_method,
    comment,
    confidence="",
):
    """Encode the supplied matching process independently of the predicate's identity grade."""
    require(
        sources and curator and mapping_justification and validation_method,
        "missing mapping method or source",
    )
    lines = original.decode().splitlines(keepends=True)
    header = next(line for line in lines if not line.startswith("#"))
    stream = io.StringIO()
    writer = csv.DictWriter(
        stream, header.rstrip("\n").split("\t"), delimiter="\t", lineterminator="\n"
    )
    grade = record["ontology_mapping"]["mapping_quality"]
    writer.writerow(
        {
            "subject_id": record["mim_id"],
            "subject_label": record["preferred_term"],
            "predicate_id": predicate_for(grade),
            "object_id": record["identifier"],
            "object_label": record["ontology_mapping"]["ontology_label"],
            "object_source": object_source_for(record["identifier"]),
            "mapping_justification": mapping_justification,
            "mapping_date": date,
            "source": "|".join(
                [*(f"MIM:{source}" for source in sources), f"MIM:curator={curator}"]
            ),
            "confidence": confidence,
            "comment": comment,
            "other": "",
            "validation_method": validation_method,
        }
    )
    lines.append(stream.getvalue())
    return "".join(rewrite(lines, date)[0]).encode()


def assay_sssom(
    original,
    record,
    date,
    source="BacDive_assay_catalog",
    *,
    attribution=None,
    comment="Neutral acid confirmed by chemical structure and source identifier.",
):
    """Encode the source and structural checks completed by the substrate intake."""
    return new_sssom(
        original,
        record,
        date,
        curator="codex_defined_substrate_intake",
        mapping_justification="semapv:CompositeMatching",
        **(
            attribution
            if attribution is not None
            else {
                "sources": (source, "ChEBI"),
                "comment": comment,
                "validation_method": "Curated source ID, canonical label and ChEBI structure",
            }
        ),
    )


def aggregate_with(original, records, timestamp, *, status="MAPPED"):
    aggregate = document(original)
    require(aggregate["total_count"] == len(aggregate["ingredients"]), "aggregate baseline count")
    require(
        status in {"MAPPED", "UNMAPPED"} and all(r["mapping_status"] == status for r in records),
        "aggregate status differs from the added records",
    )
    counter = status.lower() + "_count"
    expected = {
        **aggregate,
        "generation_date": timestamp,
        "total_count": aggregate["total_count"] + len(records),
        counter: aggregate[counter] + len(records),
        "ingredients": [*aggregate["ingredients"], *records],
    }
    text = original.decode()
    for key in ("generation_date", "total_count", counter):
        value = repr(timestamp) if key == "generation_date" else str(expected[key])
        text, count = re.subn(
            r"^" + key + r": [^\n]+$", f"{key}: {value}", text, count=1, flags=re.MULTILINE
        )
        require(count == 1, "unexpected aggregate header")
    require(text.endswith("\n"), "unexpected aggregate terminator")
    addition = yaml.safe_dump(records, sort_keys=False, allow_unicode=True)
    result = (text + addition).encode()
    require(document(result) == expected, "aggregate append changed an earlier record")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalog", "chebi", "claw", "receipt"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--accept-dry-run", type=Path)
    args = parser.parse_args()
    require(args.apply == bool(args.accept_dry_run), "apply requires a private dry-run receipt")
    prior = json.loads(args.accept_dry_run.read_bytes()) if args.accept_dry_run else {}
    if args.apply:
        require(
            prior["state"] == "dry_run_only"
            and prior["dependent_mim_head"] == BASE
            and prior["source_sha256"] == SOURCE_SHA
            and prior["chebi_sha256"] == CHEBI_SHA,
            "dry-run binding differs",
        )
    require(not args.receipt.exists(), "receipt already exists")
    require(git("rev-parse", "HEAD").decode().strip() == BASE, "wrong dependent source baseline")
    require(git("rev-parse", "HEAD", cwd=args.claw).decode().strip() == CLAW_SHA, "wrong Claw code")
    require(not git("status", "--short", "--", "data", "mappings"), "native inputs already changed")
    terms = source_evidence(args.catalog, args.chebi)
    check_archives(terms)
    owners = read_owners()
    current = load_registry(ROOT)
    validate_records(current, owners)
    path = Path("data/ingredients/mapped") / (sanitize_filename(LABEL) + ".yaml")
    require(not (ROOT / path).exists(), "destination occupied")
    name = path.as_posix()
    claw = ReviewedClaw(str(args.claw.resolve()))
    locks = claw.modules["locks"].LockManager()
    when = prior["timestamp"] if args.apply else datetime.now(timezone.utc).isoformat()
    date = when[:10]
    record = as_record(when)
    original = {
        p: (ROOT / p).read_bytes() for p in (REGISTRY_PATH, LIFECYCLE_PATH, AGGREGATE, SSSOM)
    }
    for p, raw in original.items():
        require(raw == git("show", f"{BASE}:{p}"), "tracked input differs from reviewed base")
    require(sha(original[REGISTRY_PATH]) == MINT_SHA, "wrong registry family")
    with locks.lock("mediaingredientmech", "private dependent substrate intake", timeout=240):
        require(
            load_registry(ROOT) == current
            and not git("status", "--short", "--", "data", "mappings"),
            "registry or current owners changed while preparing",
        )
        plan = allocate_ids(current, {name: record}, minted_on=date)
        record["mim_id"] = plan.assignments[name]
        validate_records(plan.registry, owners | {name: record})
        require(
            build_record_index(owners | {name: record}).lookup(record["mim_id"]) == name,
            "permanent ID resolves to another owner",
        )
        record_bytes = serialized(record, SCHEMA, "IngredientRecord")
        projected = {k: v for k, v in record.items() if k not in PER_RECORD_AUTHORED_FIELDS}
        outputs = {
            path: record_bytes,
            REGISTRY_PATH: dump_registry(plan.registry),
            AGGREGATE: aggregate_with(original[AGGREGATE], [projected], when),
            SSSOM: assay_sssom(original[SSSOM], record, date),
        }
        require(outputs[REGISTRY_PATH].startswith(original[REGISTRY_PATH]), "old mint rows differ")

        def check(target, content):
            require(content.encode() == outputs[target.relative_to(ROOT)], "staged bytes differ")

        journal = ROOT / ".temp" / "defined-substrate-intake" / "journals"
        transaction = claw.modules["transaction"].ValidatedWriteTransaction(
            ROOT, validator=check, journal_dir=journal
        )
        for member, raw in outputs.items():
            transaction.stage(member, raw.decode())
        transaction.commit(apply=False)
        if args.apply:
            require(
                {str(p): sha(raw) for p, raw in outputs.items()} == prior["draft_sha256"],
                "reconstructed files differ from the accepted dry-run",
            )
            for member, raw in original.items():
                require((ROOT / member).read_bytes() == raw, "preimage changed")
            require(not (ROOT / path).exists(), "destination appeared")
            transaction.commit(apply=True)
            require(
                all((ROOT / member).read_bytes() == raw for member, raw in outputs.items()),
                "readback",
            )
            require(
                (ROOT / LIFECYCLE_PATH).read_bytes() == original[LIFECYCLE_PATH],
                "lifecycle changed",
            )
            require(document((ROOT / path).read_bytes()) == record, "owner readback")
            validate_history(ROOT, BASE)
    result = {
        "state": "dependent_native_draft" if args.apply else "dry_run_only",
        "public_mim_head": PUBLIC,
        "dependent_mim_head": BASE,
        "claw_head": CLAW_SHA,
        "claw_sha256": {path: sha(item.content) for path, item in claw.files.items()},
        "mim_id": record["mim_id"],
        "label": LABEL,
        "timestamp": when,
        "chebi": CURIE,
        "substrate_catalog_locator": LOCATOR,
        "source_sha256": SOURCE_SHA,
        "chebi_sha256": CHEBI_SHA,
        "checked_terms": terms,
        "prior_registry_count": len(current.entries),
        "registry_count": len(plan.registry.entries),
        "lifecycle_sha256": sha(original[LIFECYCLE_PATH]),
        "draft_sha256": {str(p): sha(raw) for p, raw in outputs.items()},
        "new_public_release_assertions": 0,
        "source_binding_edges": 0,
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    with args.receipt.open("x") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps({k: result[k] for k in ("state", "mim_id", "chebi", "registry_count")}))


if __name__ == "__main__":
    main()
