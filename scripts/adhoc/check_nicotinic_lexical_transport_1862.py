"""Read row 2108 proposals through KG-Microbe's native lookup emitter.

MIM #1862, 2026-12-09. Inputs are the original MIM table, the #1729 trial,
the frozen proposal and KG #2057. Write hypothetical TSVs and their readback
to a fresh directory. A single --case uses the same path as the full check.
For brand-selected, pass the native source-corrected publication selector
report in place of the historical trial.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KG = "0a2740cb0490e9f0d958ec2e6b2516f4bd39bc8f"
INPUT = "reports/successor_sssom_20261208/row-2108-scope.json"
INPUT_SHA = "3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030"
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
SUBJECT = "MIM:0001893"
OBJECT = "CHEBI:15940"
ROW_SHA = {
    "original": "e66e2f1fd8d10685769c4886df27515b829ccc5d793a19b37f23c9705cb2e967",
    "corrected": "121056e8ec13b0e957128a86e89af84fc6915b25bc4e64dc646dd4f4c62c3aa1",
    "minimal": "dbaa9a6ea11af263d160482e6bf87626c0184061fc547ab2df4d2371eefee384",
}
BRAND_SELECTED = "brand-selected"
BRAND_SELECTION = "983cc12ab89d5f79b0e8571da512a7ac2b1e41dcd771b383ced4a4c6db7b20de"
BRAND_ROW = "712e5022b365e3f97441ff0553d5da00e0b299ece6b6f07858da55b6f4e6317a"
LEXICAL_LABELS = {
    "Niacor",
    "Niaspan",
    "Nicotinate",
    "Niacin",
    "CAS:59-67-6",
    "pyridine-3-carboxylic acid",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    require(digest(raw) == expected, f"Unexpected bytes for {path.name}")
    return raw


def table_row(source):
    lines = io.StringIO(source.decode(), newline="")
    reader = csv.DictReader(
        (line for line in lines if not line.startswith("#")), delimiter="\t", strict=True
    )
    rows = list(reader)
    require(
        len(rows) == 9620 and len(set(reader.fieldnames)) == len(reader.fieldnames) == 13,
        "Table shape differs",
    )
    return rows[2107]


def gather(trial):
    evidence = json.loads(pinned(ROOT / INPUT, INPUT_SHA))
    source = table_row(pinned(ROOT / CANONICAL, evidence["input_sha256"][CANONICAL]))
    corrected = table_row(pinned(trial, evidence["input_sha256"]["trial"]))
    require(corrected == evidence["corrected_row"], "Physical trial differs from the assessed row")
    return {
        "original": source,
        "corrected": corrected,
        "minimal": evidence["proposed_for_fresh_review"]["row"],
    }


def project(refresh, name, row, output):
    row_sha = BRAND_ROW if name == BRAND_SELECTED else ROW_SHA[name]
    require(refresh.row_sha256(row) == row_sha, f"Wrong complete {name} row")
    require(
        (row["subject_id"], row["predicate_id"], row["object_id"])
        == (SUBJECT, "skos:exactMatch", OBJECT),
        "Unexpected input assertion",
    )
    token = "hypothetical_mim_row_sha256:" + row_sha
    evidence = refresh._Evidence({"CHEBI", "MIM", "CAS", "cas"})
    evidence.add_reviewed_exact(row, token)
    require(set(evidence.records) == {OBJECT}, "Unexpected target in native accumulator")
    entity = evidence.records[OBJECT]
    fields = sorted(refresh._REQUIRED_FIELDS)
    records = list(refresh._fresh_rows(OBJECT, entity, fields, row["mapping_date"]))
    encoded = (
        "\t".join(fields) + "\n" + "".join(refresh._serialize(r, fields) + "\n" for r in records)
    )
    with output.open("xb") as stream:
        stream.write(encoded.encode())
    raw = output.read_bytes()
    actual = list(
        csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t", strict=True)
    )
    require(raw == encoded.encode() and actual == records, "Physical TSV readback differs")
    require(
        all(r["object_id"] == OBJECT and r["source"] == token for r in actual),
        "Foreign native assertion",
    )
    lexical = [r for r in actual if r["subject_id"].startswith("kgm.name:")]
    typed = [r for r in actual if not r["subject_id"].startswith("kgm.name:")]
    require(
        set(entity.xrefs) == {SUBJECT} and len(typed) == 1 and typed[0]["subject_id"] == SUBJECT,
        "Unexpected typed identifier including an unintended CAS identifier",
    )
    owner = typed[0]
    require(
        owner["predicate_id"] == "skos:exactMatch"
        and owner["mapping_justification"] == row["mapping_justification"]
        and owner["confidence"] == "",
        "Owner exact assertion or downstream method changed",
    )
    shown = [r for r in lexical if r["subject_label"] in LEXICAL_LABELS]
    observed_names = [r["subject_label"] for r in shown]
    require(len(observed_names) == len(set(observed_names)), "Duplicate inspected lookup name")
    require(
        set(observed_names) == LEXICAL_LABELS.intersection(row["other"].split("|")),
        "Selected alias names did not survive exactly as expected",
    )
    require(
        all(
            r["predicate_id"] == "skos:closeMatch"
            and r["mapping_justification"] == "semapv:LexicalMatching"
            for r in shown
        ),
        "A checked synonym acquired a different lookup predicate or method",
    )
    summary = {
        "source_row_sha256": row_sha,
        "tsv_sha256": digest(raw),
        "rows": len(actual),
        "lexical_rows": len(lexical),
        "checked_lexical_close_matches": {r["subject_label"]: r["subject_id"] for r in shown},
        "typed_cas_rows": sum(r["subject_id"].casefold().startswith("cas:") for r in actual),
        "typed_owner_xref": {
            k: owner[k]
            for k in (
                "subject_id",
                "predicate_id",
                "object_id",
                "mapping_justification",
                "confidence",
            )
        },
    }
    return summary, lexical


def run(repo, trial, output, selection):
    if selection == [BRAND_SELECTED]:
        source = json.loads(pinned(trial, BRAND_SELECTION))
        require(
            source["original_withheld_row"]["disposition"] == "WITHHOLD"
            and source["selection_disposition"] is None
            and source["additional_release_decisions"] == source["additional_source_bindings"] == 0,
            "Native unassessed selector or original hold differs",
        )
        inputs = {BRAND_SELECTED: source["selected_row"]}
        input_sha = BRAND_SELECTION
    else:
        inputs = gather(trial)
        input_sha = INPUT_SHA
    # Read code from Git objects. A migrated worktree or dirty module cannot alter the inlet.
    archive = subprocess.check_output(
        [
            "git",
            "-C",
            str(repo),
            "archive",
            "--format=tar",
            KG,
            "scripts",
            "kg_microbe",
            "mappings/ingredient_name_scopes.tsv",
            "mappings/ingredient_identity_exclusions.tsv",
            "mappings/ingredient_context_dispositions.json",
            "mappings/catalase_native_authority.json",
            "mappings/catalase_historical_groundings.json",
        ]
    )
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        code = Path(tmp).resolve()
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:") as tree:
            tree.extractall(code, filter="data")
        sys.path.insert(0, str(code))
        from scripts import mim_conservative_refresh as refresh

        require(
            Path(refresh.__file__).resolve().is_relative_to(code),
            "Imported another KG-Microbe emitter",
        )
        projected = {
            name: project(refresh, name, inputs[name], output / (name + ".tsv"))
            for name in selection
        }
    receipt = describe_projection(projected, input_sha)
    with (output / "receipt.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
    require(
        json.loads((output / "receipt.json").read_bytes()) == receipt, "Receipt readback differs"
    )


def describe_projection(projected, input_sha):
    receipt = {
        "scope": "Hypothetical single-row lexical and identifier projection; each case has an independent accumulator.",
        "kg_microbe_revision": KG,
        "review_input_sha256": input_sha,
        "source_position": 2108,
        "source_bindings_added": 0,
        "release_admissions_added": 0,
        "cases": {name: summary for name, (summary, _) in projected.items()},
    }
    if set(projected) == {BRAND_SELECTED}:
        summary, names = projected[BRAND_SELECTED]
        checked_names = {r["subject_label"]: r["predicate_id"] for r in names}
        require(
            len(checked_names) == len(names) == summary["lexical_rows"],
            "Lexical name count differs",
        )
        require(
            not {"Niacor", "Niaspan", "Nicotinate"}.intersection(checked_names),
            "Excluded alias returned",
        )
        require(
            all(
                checked_names.get(name) == "skos:closeMatch"
                for name in ("Niacin", "Niacin (B3)", "CAS:59-67-6", "pyridine-3-carboxylic acid")
            ),
            "Retained aliases or their lexical predicates differ",
        )
        receipt.update(
            scope="Hypothetical downstream lookup if the one-owner native brand-corrected selection were supplied as reviewed input. The original canonical assertion is withheld.",
            original_disposition="WITHHOLD",
            upstream_release_decisions_added=0,
            lexical_labels_and_predicates=checked_names,
        )
    return receipt


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kg_repository", type=Path)
    parser.add_argument("trial", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--case", choices=(*ROW_SHA, BRAND_SELECTED))
    args = parser.parse_args()
    run(args.kg_repository, args.trial, args.output, [args.case] if args.case else list(ROW_SHA))
