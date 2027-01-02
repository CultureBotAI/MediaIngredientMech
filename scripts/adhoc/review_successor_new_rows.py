"""Review the 6,606 new MIM SSSOM rows and trial evidence-bound method corrections.

For release issue #1697, 2026-12-08. Reads the original MIM Git blobs; writes
two row reviews and a corrected canonical trial under the chosen output directory.
Use --only for the same-path canary. No record or release selection is mutated.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
import tarfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import yaml

CANDIDATE = "1aadd0e69040c2a331b8e1e6c009fcdd921b36c0"
DECEMBER = "865c13d8e6be03144d555babcc4e916ba98eef68"
SOURCE = "mappings/ingredient_mappings.sssom.tsv"
FIRST = "reports/rhea_chemical_inventory_20261208/reviewed-materials.tsv"
CLASSES = "reports/reviewed_rhea_classes_20261208/full-review/residual.tsv"
MOLECULES = "reports/rhea_declared_molecules_20261208/full-review.json"
MOLECULE_READBACK = "reports/rhea_declared_molecules_20261208/native-readback.json"
SUBSTRATES = "reports/reviewed_substrate_intake_20261208/dispositions.tsv"
FIRST_EMPIRICAL = "reports/defined_substrate_intake_20261208/README.md"
DSMZ = "reports/mediadive_owner_intake_20261208/native-readback.json"
KEYS = ("subject_id", "predicate_id", "object_id")
FIELDS = (
    "source_position",
    *KEYS,
    "row_sha256",
    "owner_record",
    "owner_record_sha256",
    "disposition",
    "review_reason",
    "evidence",
)
HEX = re.compile(r"[0-9a-f]{64}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t", strict=True))


def indexed(items, key):
    result = {row[key]: row for row in items}
    require(len(items) == len(result), f"duplicate {key} in underlying evidence")
    return result


def canonical(raw):
    lines = raw.decode().splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if not line.startswith("#"))
    reader = csv.DictReader(lines[start:], delimiter="\t", strict=True)
    parsed = []
    literal = []
    left = start + 1
    for row in reader:
        right = start + reader.line_num
        parsed.append(row)
        literal.append("".join(lines[left:right]))
        left = right
    return "".join(lines[: start + 1]), parsed, literal


def native_owners(root, selected):
    content = git(root, "archive", CANDIDATE, "data/ingredients")
    owners = {}
    loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)
    with tarfile.open(fileobj=io.BytesIO(content)) as members:
        for entry in members:
            if not entry.isfile() or not entry.name.endswith(".yaml"):
                continue
            raw = members.extractfile(entry).read()
            # All native owners use a top-level literal accession declaration.
            match = re.findall(rb"^mim_id: (MIM:\d{7})$", raw, re.MULTILINE)
            require(len(match) == 1, f"invalid native accession declaration in {entry.name}")
            owner = match[0].decode()
            require(owner not in owners, f"duplicate native owner: {owner}")
            owners[owner] = None
            if owner in selected:
                record = yaml.load(raw, Loader=loader)
                require(record["mim_id"] == owner, f"native registration differs: {owner}")
                owners[owner] = (entry.name, digest(raw), record)
    return owners


class Evidence:
    def __init__(self, root):
        def blob(name):
            return git(root, "show", f"{CANDIDATE}:{name}")

        self.first = indexed(rows(blob(FIRST)), "source_id")
        self.classes = indexed(rows(blob(CLASSES)), "source_id")
        self.molecules = indexed(json.loads(blob(MOLECULES))["cases"], "source_id")
        self.molecular_readback = json.loads(blob(MOLECULE_READBACK))["owners"]
        self.substrates = indexed(
            [r for r in rows(blob(SUBSTRATES)) if r["review_decision"] == "ADMIT"], "mim_id"
        )
        self.empirical = {}
        for line in blob(FIRST_EMPIRICAL).decode().splitlines():
            data = [c.strip() for c in line.strip("|").split("|")]
            if len(data) == 4 and re.fullmatch(r"MIM:\d{7}", data[0]):
                self.empirical[data[0]] = data[1:]
        require(len(self.empirical) == 14, "incomplete first native empirical receipt")
        self.dsmz = json.loads(blob(DSMZ))["owners"]["mediadive.ingredient:2437"]

    def identity(self, record, sha, chemical, event):
        """Return path and evidence for this exact chemical form, with an explicit decision."""
        owner, target = record["mim_id"], chemical["ontology_id"]
        label = chemical["ontology_label"]
        grade = chemical["mapping_quality"]
        notes = chemical["evidence"][0]["notes"]
        formula = record.get("chemical_properties", {}).get("molecular_formula")
        origin = chemical["evidence"][0]["source"]
        if "Rhea" in origin:
            category = event.get("inventory_category_evidence", {})
            source = category.get("source_evidence_sha256", "")
            identity = category.get("identity_evidence_sha256", "")
            require(
                category.get("category") == "BIOCHEMICAL_REACTION_SUBSTRATE"
                and category.get("source_role") == "reaction_input"
                and category.get("source_material_id") == target
                and HEX.fullmatch(source)
                and HEX.fullmatch(identity),
                f"native Rhea evidence differs: {owner}",
            )
            if record["ingredient_type"] == "CHEMICAL_CLASS":
                fact = self.classes[target]
                checked = (
                    fact["action"] == "PROPOSE_AT_DECLARED_SCOPE"
                    and fact["identity_scope"] == "chemical_class"
                    and not fact["owner_id"]
                    and fact["whole_material_id"] == target
                    and fact["preferred_name"] == label
                    and fact["source_evidence_sha256"] == source
                    and fact["material_proof_sha256"] == identity
                    and fact["authority_definition_sha256"] in notes
                    and not record.get("chemical_properties")
                )
                return checked, CLASSES, identity, "source identifier and whole-class definition"
            if (
                target in self.molecules
                and self.molecules[target]["disposition"] == "PROPOSE_DECLARED_MOLECULAR_MATERIAL"
            ):
                fact = self.molecules[target]
                proof = self.molecular_readback[owner]
                checked = (
                    fact["current_chemistry_confirmed_from_inchi"]
                    and not fact["explicit_prior_identifier_hold"]
                    and fact["role_sha256"] == source
                    and fact["exact_authority_name"] == label
                    and fact["formula"] == formula
                    and proof["source_id"] == target
                    and proof["owner_sha256"] == sha
                    and proof["identity_evidence_sha256"] == identity
                    and identity in notes
                )
                return checked, MOLECULES, identity, "source identifier and declared molecular form"
            fact = self.first[target]
            checked = (
                fact["action"] == "NEW_DISTINCT"
                and fact["shortlisted"] == "true"
                and fact["chebi_id"] == target
                and fact["preferred_name"] == label
                and fact["formula"] == formula
                and bool(fact["charge"])
                and re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", fact["inchikey"]) is not None
                and source == fact["source_evidence_sha256"]
                and identity == fact["identity_evidence_sha256"]
                and source in notes
                and identity in notes
            )
            return (
                checked,
                FIRST,
                identity,
                "source identifier, chemical formula, charge and structure key",
            )
        if owner == self.dsmz["mim_id"]:
            fact = self.dsmz
            checked = (
                fact["external_target"] == target == "CHEBI:27407"
                and fact["owner_sha256"] == sha
                and "PubChem CID 3830" in notes
                and "InChI" in notes
                and formula == "C10H9N5O"
            )
            return (
                checked,
                DSMZ,
                digest(compact(fact).encode()),
                "source PubChem identifier and full ChEBI/PubChem InChI",
            )
        if owner in self.substrates:
            fact = self.substrates[owner]
            checked = (
                fact["chebi_id"] == target
                and fact["label"] == label
                and grade == "EXACT_MATCH"
                and bool(formula)
                and re.search(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", notes) is not None
            )
            return (
                checked,
                SUBSTRATES,
                digest(compact(fact).encode()),
                "source material label, accession and ChEBI form",
            )
        label_at_review, reviewed_term, provider = self.empirical[owner]
        checked = (
            reviewed_term == target
            and label_at_review == label
            and grade == "EXACT_MATCH"
            and bool(formula)
            and provider.split()[0] in origin
            and re.search(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", notes) is not None
        )
        return (
            checked,
            FIRST_EMPIRICAL,
            digest(compact(self.empirical[owner]).encode()),
            "source identifier, original label and ChEBI structure",
        )


def review_row(pos, row, minted, subjects, targets, owners, proofs):
    owner, target = row["subject_id"], row["object_id"]
    path, sha, record = owners[owner]
    chemical = record["ontology_mapping"]
    data = chemical["evidence"]
    require(
        len(data) == 1
        and data[0]["evidence_type"] == "DATABASE_MATCH"
        and data[0]["evidence_source"] == "DATABASE",
        f"unreviewed origin type: {owner}",
    )
    events = [
        event
        for event in record["curation_history"]
        if event.get("curator") and "MIM:curator=" + event["curator"] in row["source"].split("|")
    ]
    require(len(events) == 1, f"nonunique original event for {owner}")
    event = events[0]
    verified, ref, evidence_key, basis = proofs.identity(record, sha, chemical, event)
    origin = data[0]["source"]
    if ref in {FIRST, CLASSES, MOLECULES}:
        provider = "Rhea_chemical_vocabulary"
        expected_comment = (
            "Reviewed identity of the complete named Rhea chemical class."
            if ref == CLASSES
            else "Reviewed identity of a Rhea biochemical reaction input."
        )
        validation = (
            "Reviewed Rhea class identity and frozen ChEBI definition"
            if ref == CLASSES
            else "Reviewed Rhea chemical identity and frozen ChEBI structure"
        )
        curator = "codex_reviewed_chemical_inventory"
    else:
        providers = {
            "BacDive assay catalog and ChEBI": "BacDive_assay_catalog",
            "ChEBI and BacDive_assay_catalog": "BacDive_assay_catalog",
            "ChEBI and BacDive_material_vocabulary": "BacDive_material_vocabulary",
            "ChEBI and Madin_et_al": "Madin_et_al",
            "DSMZ MediaDive, PubChem and ChEBI": "DSMZ_MediaDive",
        }
        provider = providers.get(origin)
        expected_comment = (
            "Neutral acid confirmed by chemical structure and source identifier."
            if owner == "MIM:0003369"
            else "The source chemical identifier and ChEBI structure agree with the specified material."
        )
        validation = "Curated source ID, canonical label and ChEBI structure"
        curator = "codex_defined_substrate_intake"
    checks = {
        "owner_or_ontology_identity": (
            chemical["mapping_quality"] == "EXACT_MATCH"
            and chemical["ontology_source"] == "CHEBI"
            and record["mapping_status"] == "MAPPED"
            and record["identifier"] == chemical["ontology_id"] == target
            and row["subject_label"] == record["preferred_term"]
            and row["object_label"] == chemical["ontology_label"]
        ),
        "active_mint": minted["status"] == "active" and not minted["replaced_by"],
        "predicate_or_object_source": row["predicate_id"] == "skos:exactMatch"
        and row["object_source"] == "obo:chebi.owl",
        "assertion_context": not row["other"]
        and row["mapping_date"] == datetime.fromisoformat(event["timestamp"]).date().isoformat(),
        "source_and_attribution": bool(provider)
        and curator == event["curator"]
        and row["source"] == f"MIM:{provider}|MIM:ChEBI|MIM:curator={curator}",
        "comment_and_validation": row["comment"] == expected_comment
        and row["validation_method"] == validation,
        "distinct_subject_and_target": subjects[owner] == targets[target] == 1,
        "independent_form_record": verified,
    }
    require(
        row["mapping_justification"] == "semapv:LexicalMatching" and row["confidence"] == "0.99",
        f"unexpected original mapping metadata: {owner}",
    )
    claim = dict(
        source_position=pos, **{k: row[k] for k in KEYS}, owner_record=path, owner_record_sha256=sha
    )
    claim["evidence"] = f"{ref}#{target};{evidence_key}"
    reason = f"The intake matched {basis}. The emitted lexical-only method derives from the exact-match grade."
    missing = [k for k, ok in checks.items() if not ok]
    if missing:
        reason += " Unresolved checks: " + ", ".join(missing) + "."
    original = dict(
        claim,
        row_sha256=digest(compact(row).encode()),
        disposition="WITHHOLD",
        review_reason=reason,
    )
    proposed = dict(row)
    if not missing:
        proposed["mapping_justification"] = "semapv:CompositeMatching"
        proposed["confidence"] = ""
        if ref == DSMZ:
            proposed["source"] = proposed["source"].replace(
                "|MIM:ChEBI|", "|MIM:PubChem|MIM:ChEBI|"
            )
            proposed["comment"] = (
                "The MediaDive PubChem identifier and the ChEBI target agree on the complete Standard InChI."
            )
            proposed["validation_method"] = (
                "Reviewed the PubChem and ChEBI molecular formula, charge and complete Standard InChI"
            )
    decision = "WITHHOLD" if missing else "SUPPORTED"
    corrected_reason = (
        reason
        if missing
        else f"Verified the exact form using {basis}, the current owner, source, date and labels. The method records the combined checks."
    )
    corrected = dict(
        claim,
        row_sha256=digest(compact(proposed).encode()),
        disposition=decision,
        review_reason=corrected_reason,
        original_row_sha256=original["row_sha256"],
    )
    return original, corrected, proposed


def write_report(path, contents, fields=FIELDS):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(contents)
    require(len(rows(path.read_bytes())) == len(contents), f"incomplete written review: {path}")


def emit_reviewed(column_header, record, original, proposed):
    """Use each cohort's native writer and compare every resulting cell to its review."""
    import intake_defined_assay_substrate as intake
    import intake_mediadive_source_owners as mediadive
    import register_reviewed_reaction_substrates as reactions

    date = original["mapping_date"]
    source = original["source"].split("|")[0].removeprefix("MIM:")
    if source == "Rhea_chemical_vocabulary":
        result = reactions.canonical_rows(column_header, [record], date)
    elif record["mim_id"] == "MIM:0003369":
        result = intake.assay_sssom(column_header, record, date)
    else:
        result = intake.assay_sssom(
            column_header,
            record,
            date,
            source,
            attribution=mediadive.KINETIN_ATTRIBUTION if source == "DSMZ_MediaDive" else None,
            comment="The source chemical identifier and ChEBI structure agree with the specified material.",
        )
    require(
        result.startswith(column_header) and rows(result) == [proposed],
        f"live native intake serialization disagrees with reviewed cells for {record['mim_id']}",
    )
    return result[len(column_header) :].decode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--kgm-transforms",
        type=Path,
        required=True,
        help="Frozen KG-Microbe ontology transform directory",
    )
    parser.add_argument("--only", help="Check one selected MIM accession and only correct its row")
    args = parser.parse_args()
    original = git(args.repo, "show", f"{CANDIDATE}:{SOURCE}")
    require(
        digest(original) == "56bc5ae512b9f92f3a0f25652c7bef73ebb8a90ec1b6aa109510c939135ed303",
        "unexpected source",
    )
    header, source, literal = canonical(original)
    _, old, old_literal = canonical(git(args.repo, "show", f"{DECEMBER}:{SOURCE}"))
    require(
        len(old) == 3014 and len(source) == 9620 and literal[: len(old)] == old_literal,
        "December scope changed",
    )
    cohort = [
        (n, r)
        for n, r in enumerate(source[len(old) :], len(old) + 1)
        if not args.only or r["subject_id"] == args.only
    ]
    require(len(cohort) == (1 if args.only else 6606), "wrong review cohort")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import validate_sssom_invariants as validator

    validator.KGM_TRANSFORMS_DIR = args.kgm_transforms.resolve()
    labels = validator._load_ontology_labels("CHEBI")
    require(labels, "missing native KG-Microbe ChEBI transform")
    terms = [row for _, row in cohort]
    term_receipt = {
        "selected": len(terms),
        "absent": sorted(row["object_id"] for row in terms if row["object_id"] not in labels),
        "label_mismatch": sorted(
            row["object_id"] for _, row, _ in validator.evaluate_rule_b4(terms)
        ),
        "ontology_sha256": digest((args.kgm_transforms / "chebi_nodes.tsv").read_bytes()),
    }
    require(
        term_receipt["ontology_sha256"]
        == "c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152"
        and term_receipt["selected"] == len(cohort)
        and not term_receipt["absent"]
        and not term_receipt["label_mismatch"],
        "the exact native ChEBI vocabulary or its B4 term/label check differs",
    )
    registry = indexed(
        rows(git(args.repo, "show", f"{CANDIDATE}:data/ids/mim_id_registry.tsv")), "mim_id"
    )
    owners = native_owners(args.repo, {r["subject_id"] for _, r in cohort})
    subjects = Counter(row["subject_id"] for row in source)
    targets = Counter(
        row["object_id"] for row in source if row["predicate_id"] == "skos:exactMatch"
    )
    proofs = Evidence(args.repo)
    column_header = header.splitlines(keepends=True)[-1].encode()
    before, after = [], []
    for position, row in cohort:
        prior, current, proposed = review_row(
            position, row, registry[row["subject_id"]], subjects, targets, owners, proofs
        )
        before.append(prior)
        after.append(current)
        if current["disposition"] == "SUPPORTED":
            literal[position - 1] = emit_reviewed(
                column_header, owners[row["subject_id"]][2], row, proposed
            )
    args.output.mkdir(parents=True, exist_ok=True)
    write_report(args.output / "new_rows.tsv", before)
    write_report(args.output / "corrected_new_rows.tsv", after, (*FIELDS, "original_row_sha256"))
    trial = args.output / "trial.sssom.tsv"
    trial.write_bytes((header + "".join(literal)).encode())
    _, persisted, retained = canonical(trial.read_bytes())
    require(
        len(persisted) == len(source) and retained[: len(old)] == old_literal,
        "trial readback failed",
    )
    for approval in after:
        require(
            approval["row_sha256"]
            == digest(compact(persisted[approval["source_position"] - 1]).encode()),
            "trial row stale",
        )
    receipt = {
        "source_revision": CANDIDATE,
        "december_revision": DECEMBER,
        "first_unchanged_data_rows": len(old),
        "new_source_positions_reviewed": len(cohort),
        "native_writer_rows_confirmed": sum(r["disposition"] == "SUPPORTED" for r in after),
        "kgm_term_check": term_receipt,
        "original_sha256": digest(original),
        "corrected_sha256": digest(trial.read_bytes()),
        "original_review_sha256": digest((args.output / "new_rows.tsv").read_bytes()),
        "corrected_review_sha256": digest((args.output / "corrected_new_rows.tsv").read_bytes()),
    }
    (args.output / "new_row_validation.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(
        compact(
            {
                "original": Counter(i["disposition"] for i in before),
                "trial": Counter(i["disposition"] for i in after),
                "canonical_trial_sha256": digest(trial.read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    main()
