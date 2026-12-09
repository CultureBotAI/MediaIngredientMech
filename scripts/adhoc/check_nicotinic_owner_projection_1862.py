"""Project the bounded nicotinic-acid owner correction through the native Claw writer.

MIM #1862, 2026-12-09. Read the pinned 2,144-owner diagnostic generation, its
SSSOM, Claw files and original KG stream. Emit one physical row per selected
owner version in a fresh directory and check the existing baseline row bytes.
"""

import argparse
import copy
import csv
import hashlib
import io
import json
import tempfile
from pathlib import Path
from types import ModuleType

from mediaingredientmech.curate import curation_successor as successor

ROOT = Path(__file__).resolve().parents[2]
CLAW_REVISION = "ce1892be1249f919d058dfba29c8c765ba10adda"
MANIFEST = "3c6d4948fb53b3b2d185d35e50620658f7dfcc6280d70cb5fcf1e9abba53f434"
BASELINE = "3120e359fadec9afeb54a7e922961ebcbd3f3f08b5a8fd9b1a47966743a8ab62"
CORRECTION = "4b45a985137059bef7d49d19aa0cf1eddbe52b85c375893065d1aaa076765170"
SCHEMA = "src/mediaingredientmech/schema/mediaingredientmech.yaml"
SUBJECT = "MIM:0001893"
SOURCE_CODE = {
    "src/mediaingredientmech/curate/curation_successor.py": "30182aa967f4a78f3afc76b4cee3a9f82d4d58fc43617f8e31e804fa2b0b2e4f",
    "src/mediaingredientmech/curate/curation_event.py": "22dc7ed373e356045c472b0bfa61c7e4915bd9aabc34fac108e21789b01acc34",
    "src/mediaingredientmech/validation/write_validated.py": "4fef2616a210a17f572bd10e7bfb456e76a5acdeb2a54147913d60be1f82bb5e",
}
HELD = "de1f5b7128eb912c9cce26174aa6aed29fca26786fc000262a935776ed3d69c3"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    require(sha(raw) == expected, f"Different {path.name}")
    return raw


def suffix_after(path, folder):
    parts = Path(path).parts
    require(parts.count(folder) == 1, f"Ambiguous {folder} path")
    return Path(*parts[parts.index(folder) :])


def producer(generation, source, tmp):
    inputs = generation["producer_import_snapshot"]
    (entry,) = [name for name in inputs if name.endswith("/scripts/build_mim_ingredient_sssom.py")]
    old_root = Path(entry).parents[1]
    code = {}
    for name, expected in inputs.items():
        relative = Path(name).relative_to(old_root)
        dst = tmp / relative
        raw = pinned(source / relative, expected)
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(raw)
        code[dst] = raw
    entry = tmp / "scripts/build_mim_ingredient_sssom.py"
    native = ModuleType("captured_nicotinic_projection")
    native.__file__ = str(entry)
    exec(compile(code[entry], str(entry), "exec"), native.__dict__)
    require(native._IMPORTED_PRODUCER_BYTES == code, "Loaded Claw implementation differs")
    return native


def owner_change(before, after, correction):
    for path, expected in SOURCE_CODE.items():
        require(
            sha(successor._CAPTURE.files[path][0]) == expected, "Different native MIM source rule"
        )
    delta = successor._delta(before, after)
    require(
        set(delta) == {"synonyms", "curation_history"} <= successor.EDITABLE,
        "Unsupported source change",
    )
    require(before["mim_id"] == after["mim_id"] == SUBJECT, "Permanent identifier changed")
    expected = copy.deepcopy(before["synonyms"])
    changed = []
    for item in expected:
        if item["synonym_text"] in {"Niacor", "Niaspan"}:
            require(item["synonym_type"] == "EXACT_SYNONYM", "Unexpected original label type")
            item["synonym_type"] = "REJECTED_LABEL"
            changed.append(item["synonym_text"])
    require(changed == correction["rejected_labels"] == ["Niacor", "Niaspan"], "Wrong brand set")
    require(after["synonyms"] == expected, "Other native names, sources, or status changed")
    reconstructed = {"curation_history": copy.deepcopy(before["curation_history"])}
    successor.record_curation_event(reconstructed, **correction["event"])
    require(
        after["curation_history"] == reconstructed["curation_history"], "Unexpected native event"
    )
    pinned(ROOT / SCHEMA, "5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb")
    require(
        not successor.validate_ingredient(after, schema_path=ROOT / SCHEMA), "Invalid source record"
    )
    successor._CAPTURE.verify()


def current_hold():
    path = ROOT / "reports/successor_sssom_20261208/changed_owners.tsv"
    rows = csv.DictReader(
        io.StringIO(pinned(path, HELD).decode(), newline=""), delimiter="\t", strict=True
    )
    (held,) = [r for r in rows if r["subject_id"] == SUBJECT]
    require(
        (held["source_position"], held["disposition"], held["row_sha256"])
        == ("2108", "WITHHOLD", "e66e2f1fd8d10685769c4886df27515b829ccc5d793a19b37f23c9705cb2e967"),
        "Different canonical review decision",
    )
    return {k: held[k] for k in ("source_position", "row_sha256", "disposition")}


def inventory(generation, mim, native, inputs):
    paths = generation["owner_subjects"]
    require(
        set(paths) == set(generation["mapped_record_paths"]) and len(paths) == 2144,
        "Different scoped owner population",
    )
    records = {}
    for name, subject in paths.items():
        path = mim / suffix_after(name, "data")
        record = native._STABLE_PRODUCER.load_owner_record(pinned(path, inputs[name]))
        require(record["mim_id"] == subject and subject not in records, "Owner identity mismatch")
        records[subject] = record
    return records


def physical_row(raw):
    lines = [
        line for line in raw.splitlines(keepends=True) if line.startswith(SUBJECT.encode() + b"\t")
    ]
    require(len(lines) == 1, "Expected exactly one physical scoped subject row")
    return lines[0]


def decoded_row(raw):
    parts = [line for line in raw.decode().splitlines(keepends=True) if not line.startswith("#")]
    rows = list(csv.DictReader(parts, delimiter="\t", strict=True))
    require(len(rows) == 1, "Expected a one-row native product")
    return rows[0]


def project(args):
    generation = json.loads(
        pinned(args.baseline.with_name(args.baseline.name + ".manifest.json"), MANIFEST)
    )
    require(
        generation["source_revisions"]["claw"] == CLAW_REVISION
        and not generation["reviewed_primary_methods"],
        "Unexpected stable source profile",
    )
    original = pinned(args.baseline, BASELINE)
    (original_sidecar_pin,) = [
        item["sha256"] for item in generation["artifacts"] if item["role"] == "suppressed_aliases"
    ]
    original_events = pinned(
        args.baseline.with_name("suppressed_aliases.tsv"), original_sidecar_pin
    )
    saved_events = list(
        csv.DictReader(
            io.StringIO(original_events.decode(), newline=""), delimiter="\t", strict=True
        )
    )
    require(
        not any(row["subject_id"] == SUBJECT for row in saved_events),
        "Original scoped owner has a suppression",
    )
    require(
        [a["sha256"] for a in generation["artifacts"] if a["role"] == "sssom"] == [BASELINE],
        "Scoped manifest/SSSOM mismatch",
    )
    correction = json.loads(
        pinned(ROOT / "reports/successor_sssom_20261208/row-2108-owner-correction.json", CORRECTION)
    )
    inputs = {e["path"]: e["sha256"] for e in generation["source_inputs"]}
    (kg_pin,) = [
        value
        for name, value in inputs.items()
        if name.endswith("/kgmicrobe_unified_entity_mappings.sssom.tsv.gz")
    ]
    require(
        [
            value
            for name, value in inputs.items()
            if name.endswith("/kg_microbe_residual_p25_categorized.json")
        ]
        == [None],
        "Scoped baseline has additional residual evidence",
    )
    source_path = args.mim / correction["owner"]
    raw_owner = pinned(source_path, correction["before_sha256"])
    changed = pinned(args.proposed, correction["proposed_yaml_sha256"])
    args.output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(dir=args.output) as directory:
        tmp = Path(directory).resolve()
        native = producer(generation, args.claw, tmp / "claw")
        records = inventory(generation, args.mim, native, inputs)
        before = records[SUBJECT]
        require(
            native._STABLE_PRODUCER.load_owner_record(raw_owner) == before,
            "Wrong native source selected",
        )
        after = native._STABLE_PRODUCER.load_owner_record(changed)
        owner_change(before, after, correction)
        owned = native.build_owner_index(records)
        require(
            owned == native.build_owner_index({**records, SUBJECT: after}),
            "Other ownership conditions changed",
        )
        kg = tmp / "source.tsv.gz"
        kg.write_bytes(pinned(args.kg, kg_pin))
        sources, labels = native.load_kgm_source_index(kg), native.load_kgm_labels(kg)
        products = {}
        sidecars = {}
        for tag, record in [("baseline", before), ("proposed", after)]:
            events = []
            rows = native._row_from_yaml(
                source_path,
                {},
                sources,
                labels,
                generation["canonical_label_resolution"],
                record=record,
                owners=owned,
                suppressions=events,
                stable_subject=SUBJECT,
                registry_objects=generation["registry_compatibility_objects"][SUBJECT],
            )
            out = args.output / (tag + ".sssom.tsv")
            native._write_sssom(rows, out, mim_prefix=None)
            raw = out.read_bytes()
            sidecar = args.output / (tag + ".suppressed_aliases.tsv")
            sidecar.write_bytes(native.render_suppressed_aliases(events))
            captured = sidecar.read_bytes()
            require(
                not events and captured == original_events.splitlines(keepends=True)[0],
                "The proposed or original single-owner suppression output differs from the original header-only scope",
            )
            sidecars[tag] = {"sha256": sha(captured), "rows": len(events)}
            products[tag] = decoded_row(raw)
            if tag == "baseline":
                require(
                    physical_row(raw) == physical_row(original),
                    "Baseline differs from the physical ordinary Claw row",
                )
        native._check_producer_bindings()
    before_row, after_row = products["baseline"], products["proposed"]
    old_names, new_names = before_row["other"].split("|"), after_row["other"].split("|")
    changed_fields = sorted(k for k in before_row if before_row[k] != after_row[k])
    require(
        changed_fields == ["mapping_date", "other", "source"], "Unexpected generated fields changed"
    )
    require(
        [x for x in old_names if x not in new_names] == ["Niacor", "Niaspan"]
        and new_names == [x for x in old_names if x not in {"Niacor", "Niaspan"}],
        "Different native name delta",
    )
    removed = sorted(set(before_row["source"].split("|")) - set(after_row["source"].split("|")))
    added = sorted(set(after_row["source"].split("|")) - set(before_row["source"].split("|")))
    require(
        removed == ["MIM:curator=stable_id_adoption"]
        and added == ["MIM:curator=" + correction["event"]["curator"]],
        "Unexpected source provenance delta",
    )
    require(
        after_row["mapping_date"] == correction["event"]["timestamp"][:10],
        "Unexpected postimage date",
    )
    return {
        "scope": "One authentic owner replayed against the complete 2,144-owner scoped generation. Proposed source change only.",
        "claw_revision": CLAW_REVISION,
        "generation_sha256": MANIFEST,
        "archived_table_sha256": BASELINE,
        "kg_source_sha256": kg_pin,
        "source_correction_sha256": CORRECTION,
        "complete_baseline_suppression_sha256": original_sidecar_pin,
        "single_owner_suppressions": sidecars,
        "original_canonical_decision": current_hold(),
        "source_rule_sha256": SOURCE_CODE,
        "transition_state": "Field and schema checks only. The complete native predecessor, inherited source holds, assessed request and application were outside this projection.",
        "owner": SUBJECT,
        "before_owner_sha256": sha(raw_owner),
        "proposed_owner_sha256": sha(changed),
        "archived_and_reconstructed_literal_row_sha256": sha(physical_row(original)),
        "single_owner_tsv_sha256": {
            label: sha((args.output / f"{label}.sssom.tsv").read_bytes())
            for label in ("baseline", "proposed")
        },
        "proposed_literal_row_sha256": sha(
            physical_row((args.output / "proposed.sssom.tsv").read_bytes())
        ),
        "before_row_sha256": sha(
            json.dumps(
                before_row, separators=(",", ":"), sort_keys=True, ensure_ascii=False
            ).encode()
        ),
        "proposed_row_sha256": sha(
            json.dumps(
                after_row, separators=(",", ":"), sort_keys=True, ensure_ascii=False
            ).encode()
        ),
        "changed_fields": changed_fields,
        "removed_labels": ["Niacor", "Niaspan"],
        "other_before": len(old_names),
        "other_after": len(new_names),
        "dates": [before_row["mapping_date"], after_row["mapping_date"]],
        "removed_source": removed,
        "added_source": added,
        "native_source_checks": [
            "permanent identifier and all other record fields preserved",
            "exact native curation event appended",
            "original synonym sources and text preserved",
            "record schema validates",
            "the same scoped preferred-name ownership index is reproduced",
        ],
        "source_applications": 0,
        "release_approvals": 0,
        "source_bindings": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("claw", "mim", "kg", "baseline", "proposed", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    receipt = project(args)
    with (args.output / "receipt.json").open("x", encoding="utf-8") as stream:
        json.dump(receipt, stream, ensure_ascii=False, sort_keys=True, indent=2)
        stream.write("\n")
