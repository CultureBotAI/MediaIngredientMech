"""Prepare and apply reviewed Rhea chemical inventory scopes to the native MIM registry.

December 2026. Inputs contain chemical IDs, chemical names, source role and
review digests only. The native writer preserves earlier owners and mapping
rows. Existing approved owners receive a category on their original record.
"""

import argparse
import csv
import io
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import intake_second_reviewed_cohort as previous
import yaml

native = previous.native
base = previous.predecessor
CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
START = "753f83d48674f69e80f401ae20ec959b852e27ba"
MATERIALS = "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e"
REVIEWED_MANIFESTS = {
    "canary": "3ea9b071aa378eba00f7d30ce2cd5c14cf921ac224cc593cb8cb91e0e3236dfd",
    "full": "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be",
    "existing": "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be",
}
CHEBI = native.CHEBI_SHA
CANARY = "CHEBI:52051"
EXISTING = "CHEBI:6359"
EXISTING_COMMIT = "7a47f722d7c12008bf79ed41bc738ccf2a1f50a1"
EXISTING_RECEIPT = "5bd8f0aec85dd671f587572b9ea183aa314904aadb8f2bcc5612b0276fd38e5f"
CANARY_COMMIT = "69a395b3d0d07f9bb968c329d22b2110dd7f33e7"
CANARY_RECEIPT = "73c7b0e6c6e9921f624d5fcd6c8a8a0114c9cf0e8335de277deef2cded4dad39"
ACTIONS = {"NEW_DISTINCT", "EXISTING_OWNER", "ALREADY_CLASSED", "HOLD", "UNRESOLVED"}
COLUMNS = (
    "source_id",
    "chebi_id",
    "role",
    "shortlisted",
    "action",
    "reason",
    "preferred_name",
    "formula",
    "charge",
    "inchikey",
    "cas_ids",
    "owner_id",
    "owner_record_sha256",
    "possible_owner_ids",
    "source_evidence_sha256",
    "identity_evidence_sha256",
)


def digest_json(value):
    return native.sha(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    )


def review_inputs(a):
    native.require(
        native.file_sha(a.materials) == MATERIALS and native.file_sha(a.chebi) == CHEBI,
        "incorrect original material/ChEBI snapshot",
    )
    payload = a.manifest.read_bytes()
    native.require(
        native.sha(payload) == a.manifest_sha256 == REVIEWED_MANIFESTS[a.phase],
        "reviewed manifest digest differs",
    )
    original = defaultdict(list)
    for row in previous.tsv(a.materials.read_bytes()):
        if row["producer"] == "Rhea" and row["role"] == "reaction_input":
            term = row["source_id"]
            original[term].append((row["role"], term, row["label"], row["target_id"]))
    parsed = csv.DictReader(io.StringIO(payload.decode()), delimiter="\t")
    native.require(tuple(parsed.fieldnames) == COLUMNS, "unrecognized review manifest columns")
    rows = {}
    for r in parsed:
        term = r["source_id"]
        if not re.fullmatch(r"CHEBI:[1-9][0-9]*", term):
            native.require(
                r["action"] in {"HOLD", "UNRESOLVED"},
                "opaque source endpoint cannot acquire an owner",
            )
        native.require(
            term in original
            and term not in rows
            and r["action"] in ACTIONS
            and re.fullmatch(r"[0-9a-f]{64}", r["identity_evidence_sha256"])
            and digest_json(sorted(original[term])) == r["source_evidence_sha256"],
            f"original/reviewed chemical membership differs: {term}",
        )
        native.require(
            r["role"] in {"reaction_input", "biochemical_reaction_input"} and r["reason"].strip(),
            "unqualified source role or missing decision",
        )
        rows[term] = r
    expected = {CANARY} if a.phase == "canary" else set(original)
    native.require(
        len(original) == 15555 and set(rows) == expected, "incomplete original source membership"
    )
    return rows, original


def names(rec):
    return {
        base.normalized(x)
        for x in [
            rec["preferred_term"],
            *(s["synonym_text"] for s in rec.get("synonyms") or [] if s.get("synonym_text")),
        ]
    }


def owner_filename(label, chebi_id):
    """Use the native name and leave room for the journal's same-directory temporary file."""
    stem = native.sanitize_filename(label)
    if len(stem.encode("utf-8")) <= 224:
        return stem
    suffix = "_" + chebi_id.replace(":", "_")
    prefix = stem.encode("utf-8")[: 224 - len(suffix)].decode("utf-8", errors="ignore")
    return prefix + suffix


def authority(r, original, db):
    term = r["chebi_id"]
    native.require(
        bool(re.fullmatch(r"CHEBI:[1-9][0-9]*", term)), "noncanonical reviewed chemistry"
    )
    facts = base.authority(db, term)
    aliases = {term, *facts.get("oio:hasAlternativeId", set())}
    src = r["source_id"]
    native.require(
        src in aliases and all(member[3] in aliases for member in original[src]),
        f"source ID is not a primary or explicit secondary ChEBI ID: {src}",
    )
    native.require(
        facts.get("rdfs:label") == {r["preferred_name"]},
        f"canonical chemical label differs for {src}",
    )
    if r["action"] == "NEW_DISTINCT":
        catalog_cas = {x[4:] for x in facts.get("oio:hasDbXref", ()) if x.startswith("cas:")}
        native.require(
            set(json.loads(r["cas_ids"])) <= catalog_cas, f"CAS evidence differs for {src}"
        )
        for pred, k in (
            ("chemrof:generalized_empirical_formula", "formula"),
            ("chemrof:charge", "charge"),
            ("chemrof:inchi_key_string", "inchikey"),
        ):
            native.require(r[k] and facts.get(pred) == {r[k]}, f"reviewed {k} differs for {src}")
        native.require(
            re.fullmatch(r"[A-Z]{14}-[A-Z]{10}-[A-Z]", r["inchikey"]),
            f"invalid structural identity for {src}",
        )
    return facts


def new_record(r):
    term, label = r["chebi_id"], r["preferred_name"]
    return {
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
                    "source": "Rhea chemical input vocabulary and ChEBI",
                    "notes": "Reviewed biochemical reaction input identity. Original chemical row SHA-256 "
                    + r["source_evidence_sha256"]
                    + ". Reviewed identity SHA-256 "
                    + r["identity_evidence_sha256"]
                    + ".",
                }
            ],
        },
        "chemical_properties": {"molecular_formula": r["formula"]},
    }


def append_category(rec, r, when):
    from mediaingredientmech.curate.curation_event import record_curation_event

    categories = list(rec.get("inventory_categories") or [])
    native.require(CATEGORY not in categories, "category already recorded")
    rec["inventory_categories"] = [*categories, CATEGORY]
    event = record_curation_event(
        rec,
        curator="codex_reviewed_chemical_inventory",
        action="RECORDED_REACTION_INPUT_CATEGORY",
        changes=f"Rhea biochemical reaction input material. Source SHA-256 {r['source_evidence_sha256']}. "
        f"Reviewed chemical identity SHA-256 {r['identity_evidence_sha256']}.",
        new_status=rec["mapping_status"],
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    event["inventory_category_evidence"] = {
        "category": CATEGORY,
        "source": "Rhea",
        "source_role": "reaction_input",
        "source_material_id": r["source_id"],
        "source_evidence_sha256": r["source_evidence_sha256"],
        "identity_evidence_sha256": r["identity_evidence_sha256"],
    }


def canonical_rows(original, additions, when):
    """Use the maintained mapping row encoder without copying the growing table for each entry."""
    if not additions:
        return original
    lines = original.decode().splitlines(keepends=True)
    header = next(line for line in lines if not line.startswith("#"))
    data = io.BytesIO()
    for record in additions:
        encoded = native.new_sssom(
            header.encode(),
            record,
            when[:10],
            source="Rhea_chemical_vocabulary",
            comment=(
                "Reviewed identity of the complete named Rhea chemical class."
                if record.get("ingredient_type") == "CHEMICAL_CLASS"
                else "Reviewed identity of a Rhea biochemical reaction input."
            ),
        )
        native.require(encoded.startswith(header.encode()), "native row header changed")
        row = encoded[len(header.encode()) :]
        # The common writer uses a default intake curator; keep its canonical field layout.
        fields = next(csv.DictReader(io.StringIO(header + row.decode()), delimiter="\t"))
        fields["source"] = (
            "MIM:Rhea_chemical_vocabulary|MIM:ChEBI|MIM:curator=codex_reviewed_chemical_inventory"
        )
        fields["validation_method"] = (
            "Reviewed Rhea class identity and frozen ChEBI definition"
            if record.get("ingredient_type") == "CHEMICAL_CLASS"
            else "Reviewed Rhea chemical identity and frozen ChEBI structure"
        )
        stream = io.StringIO()
        writer = csv.DictWriter(
            stream, fieldnames=header.rstrip("\n").split("\t"), delimiter="\t", lineterminator="\n"
        )
        writer.writerow(fields)
        data.write(stream.getvalue().encode())
    return "".join(native.rewrite(lines, when[:10])[0]).encode() + data.getvalue()


def collection(original, replacements, additions, when, *, group="mapped"):
    """Replace only reviewed aggregate members at their original positions and append new members."""
    if not replacements and not additions:
        return original
    raw = original.decode()
    before = native.document(original)
    starts = [m.start() for m in re.finditer(r"(?m)^- [A-Za-z_][A-Za-z0-9_]*:", raw)]
    native.require(len(starts) == len(before["ingredients"]), "unknown collection serialization")
    header = raw[: starts[0]] if starts else raw
    for key, value in (
        ("generation_date", repr(when)),
        ("total_count", str(len(before["ingredients"]) + len(additions))),
        (group + "_count", str(before[group + "_count"] + len(additions))),
    ):
        header, n = re.subn(r"(?m)^" + key + r": [^\n]+$", key + ": " + value, header, count=1)
        native.require(n == 1, "unknown collection header")
    output = [header]
    expected = []
    found = set()
    for i, old in enumerate(before["ingredients"]):
        sid = old["mim_id"]
        if sid in replacements:
            found.add(sid)
            rec = {
                k: v
                for k, v in replacements[sid].items()
                if k not in native.PER_RECORD_AUTHORED_FIELDS
            }
            old_projection = {
                k: v
                for k, v in rec.items()
                if k not in {"inventory_categories", "curation_history"}
            }
            native.require(
                old_projection
                == {
                    k: v
                    for k, v in old.items()
                    if k not in {"inventory_categories", "curation_history"}
                },
                "existing native/aggregate chemical metadata diverges",
            )
            output.append(yaml.safe_dump([rec], sort_keys=False, allow_unicode=True))
            expected.append(rec)
        else:
            output.append(raw[starts[i] : starts[i + 1] if i + 1 < len(starts) else len(raw)])
            expected.append(old)
    native.require(found == set(replacements), "missing original aggregate owner")
    if additions:
        output.append(yaml.safe_dump(additions, sort_keys=False, allow_unicode=True))
    result = "".join(output).encode()
    native.require(
        native.document(result)["ingredients"] == expected + additions, "aggregate readback differs"
    )
    return result


def chemistry_plan(a, rows, source, owners, when, skip):
    by_id = {rec["mim_id"]: (Path(p), rec) for p, rec in owners.items()}
    by_name = defaultdict(set)
    by_external = defaultdict(set)
    for rec in owners.values():
        mid = rec["mim_id"]
        for name in names(rec):
            by_name[name].add(mid)
        for item in (rec["identifier"], (rec.get("ontology_mapping") or {}).get("ontology_id")):
            if item:
                by_external[item].add(mid)

    def path_key(p):
        return unicodedata.normalize("NFC", str(p)).casefold()

    path_names = {path_key(p) for p in owners}
    plans = {}
    result = {}
    new_rows = [r for r in rows.values() if r["action"] == "NEW_DISTINCT"]
    term_counts = Counter(r["chebi_id"] for r in new_rows)
    structure_counts = Counter(r["inchikey"] for r in new_rows)
    name_counts = Counter(base.normalized(r["preferred_name"]) for r in new_rows)
    owner_counts = Counter(r["owner_id"] for r in rows.values() if r["action"] == "EXISTING_OWNER")
    suffixes = defaultdict(lambda: 1)
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, r in rows.items():
            action = r["action"]
            entry = {"action": action, "identity_evidence_sha256": r["identity_evidence_sha256"]}
            result[sid] = entry
            if sid in skip:
                entry["already_applied"] = True
                continue
            if action in {"HOLD", "UNRESOLVED"}:
                continue
            facts = authority(r, source, db)
            term = r["chebi_id"]
            label = r["preferred_name"]
            if action in {"EXISTING_OWNER", "ALREADY_CLASSED"}:
                mid = r["owner_id"]
                native.require(
                    mid in by_id and r["owner_record_sha256"], "previous owner is required"
                )
                path, original = by_id[mid]
                native.require(
                    native.file_sha(native.ROOT / path) == r["owner_record_sha256"],
                    f"owner changed for {sid}",
                )
                native.require(
                    mid in json.loads(r["possible_owner_ids"])
                    or json.loads(r["possible_owner_ids"]) == [],
                    "reviewed owner absent from evidence",
                )
                if action == "ALREADY_CLASSED":
                    native.require(
                        CATEGORY in (original.get("inventory_categories") or []),
                        "missing historical category",
                    )
                    continue
                if owner_counts[mid] > 1:
                    entry["action"] = "WRITER_HOLD"
                    entry["reason"] = (
                        "Multiple distinct source records propose the same existing owner."
                    )
                    continue
                current_target = (original.get("ontology_mapping") or {}).get("ontology_id") or ""
                if (current_target.startswith("CHEBI:") and current_target != sid) or original[
                    "mapping_status"
                ] in {"REJECTED", "AMBIGUOUS"}:
                    entry.update(
                        action="WRITER_HOLD",
                        reason="The source material conflicts with the existing owner identity or disposition.",
                    )
                    continue
                rec = deepcopy(original)
                is_new = False
            else:
                native.require(
                    action == "NEW_DISTINCT"
                    and not r["owner_id"]
                    and not r["owner_record_sha256"]
                    and not json.loads(r["possible_owner_ids"]),
                    "new material has an unresolved owner",
                )
                ns = {base.normalized(x) for x in {label, *facts.get("oio:hasExactSynonym", set())}}
                ext = {
                    term,
                    *facts.get("oio:hasAlternativeId", set()),
                    *("cas:" + x.removeprefix("cas:") for x in json.loads(r["cas_ids"])),
                }
                conflict = set().union(*(by_name[n] for n in ns), *(by_external[k] for k in ext))
                if (
                    conflict
                    or term_counts[term] > 1
                    or structure_counts[r["inchikey"]] > 1
                    or name_counts[base.normalized(label)] > 1
                ):
                    entry["action"] = "WRITER_HOLD"
                    entry["reason"] = (
                        "Existing owner or duplicate approved term/structure needs source adjudication."
                    )
                    entry["owner_leads"] = sorted(conflict)
                    continue
                rec = new_record(r)
                # The normal exporter preserves existing filenames and appends numeric suffixes for collisions.
                stem = owner_filename(label, term)
                path = Path("data/ingredients/mapped") / (stem + ".yaml")
                suffix = suffixes[stem.casefold()]
                while path_key(path) in path_names or (native.ROOT / path).exists():
                    suffix += 1
                    path = Path("data/ingredients/mapped") / (stem + "_" + str(suffix) + ".yaml")
                path_names.add(path_key(path))
                suffixes[stem.casefold()] = suffix
                is_new = True
            append_category(rec, r, when)
            plans[path] = (rec, is_new, sid)
    return plans, result


def apply_stage(a, rows, source, head, when, approved, prior):
    owners = native.read_owners()
    selected = {EXISTING: rows[EXISTING]} if a.phase == "existing" else rows
    skip = {CANARY, EXISTING} if a.phase == "full" and prior else set()
    plans, decisions = chemistry_plan(a, selected, source, owners, when, skip)
    if a.phase == "canary":
        native.require(
            len(plans) == 1 and next(iter(plans.values()))[1],
            "canary must create exactly one eligible owner",
        )
    if a.phase == "existing":
        native.require(
            len(plans) == 1
            and not next(iter(plans.values()))[1]
            and rows[EXISTING]["owner_id"] == "MIM:0001502",
            "incorrect existing-owner canary",
        )
    return persist_plans(
        a,
        rows,
        head,
        when,
        approved,
        owners,
        plans,
        decisions,
        case_count=len(selected),
        canary_id=CANARY,
        baseline=START,
    )


def persist_plans(
    a,
    rows,
    head,
    when,
    approved,
    owners,
    plans,
    decisions,
    *,
    case_count,
    canary_id,
    baseline,
    source_role="biochemical_reaction_input",
    source_sha256=MATERIALS,
    category=CATEGORY,
):
    """Use the native locked allocator, schema writer and cross-file journal for an adjudicated cohort."""
    from mediaingredientmech.stable_ids import (
        allocate_ids,
        dump_registry,
        load_registry,
        validate_history,
        validate_records,
    )

    current = load_registry(native.ROOT)
    validate_records(current, owners)
    native.require(plans, "no actionable material owners")
    claw = native.ReviewedClaw(str(a.claw.resolve()))
    repo = native.ROOT
    originals = {
        p: (repo / p).read_bytes()
        for p in (
            native.REGISTRY_PATH,
            native.LIFECYCLE_PATH,
            native.SSSOM,
            native.AGGREGATE,
            native.AGGREGATE.with_name("unmapped_ingredients.yaml"),
        )
    }
    native.require(
        all(raw == native.git("show", f"{head}:{path}") for path, raw in originals.items()),
        "source tree changed",
    )
    native.require(
        not native.git("status", "--short", "--", "data", "mappings"), "dirty native input"
    )
    plan = allocate_ids(
        current, {str(path): rec for path, (rec, _, _) in plans.items()}, minted_on=when[:10]
    )
    outputs = {}
    new = []
    existing = defaultdict(dict)
    member_info = {}
    for path, (rec, is_new, source_id) in sorted(plans.items()):
        mid = plan.assignments[str(path)]
        rec["mim_id"] = mid
        raw = native.serialized(rec, native.SCHEMA, "IngredientRecord")
        outputs[path] = raw
        if is_new:
            new.append(rec)
        else:
            existing[path.parent.name][mid] = rec
        member_info[source_id] = {
            "mim_id": mid,
            "owner_path": str(path),
            "owner_sha256": native.sha(raw),
            "label": rec["preferred_term"],
            "record_mapping_status": rec["mapping_status"],
            "inventory_categories": rec.get("inventory_categories", []),
            "chebi_id": rows[source_id]["chebi_id"],
            "new_owner": is_new,
        }
        if rec.get("ingredient_type") == "CHEMICAL_CLASS":
            member_info[source_id]["ingredient_type"] = "CHEMICAL_CLASS"
        if rec["mapping_status"] == "UNMAPPED":
            member_info[source_id].update(
                native_identifier=rec["identifier"],
                external_target=None,
                source_material_id=rows[source_id]["source_material_id"],
            )
    validate_records(plan.registry, owners | {str(p): r for p, (r, _, _) in plans.items()})
    outputs[native.REGISTRY_PATH] = dump_registry(plan.registry)
    native.require(
        outputs[native.REGISTRY_PATH].startswith(originals[native.REGISTRY_PATH]),
        "prior mint bytes changed",
    )
    additions = {
        group: [r for r in new if r["mapping_status"] == group.upper()]
        for group in ("mapped", "unmapped")
    }
    native.require(sum(map(len, additions.values())) == len(new), "unrecognized new owner status")
    outputs[native.SSSOM] = canonical_rows(originals[native.SSSOM], additions["mapped"], when)
    for cat in ("mapped", "unmapped"):
        path = native.AGGREGATE.with_name(cat + "_ingredients.yaml")
        updated = collection(originals[path], existing[cat], additions[cat], when, group=cat)
        if updated != originals[path]:
            outputs[path] = updated
    digests = {str(p): native.sha(raw) for p, raw in outputs.items()}
    result = {
        "state": "dependent_native_draft" if approved else "dry_run_only",
        "phase": a.phase,
        "timestamp": when,
        "baseline": head,
        "source_sha256": source_sha256,
        "manifest_sha256": a.manifest_sha256,
        "source_role": source_role,
        "category": category,
        "case_count": case_count,
        "outcomes": dict(Counter(v["action"] for v in decisions.values())),
        "canary_row_sha256": digest_json(rows[canary_id]),
        "new_owners": len(new),
        "category_only_updates": len(plans) - len(new),
        "registry_count": len(plan.registry.entries),
        "source_binding_edges": 0,
        "draft_sha256": digests,
        "members": member_info,
        "writer_holds": {s: v for s, v in decisions.items() if v["action"] == "WRITER_HOLD"},
    }
    if approved:
        native.require(
            approved == {**result, "state": "dry_run_only"},
            "reviewed dry-run data or evidence changed",
        )

    def validator(path, text):
        native.require(
            native.sha(text.encode()) == digests[str(path.relative_to(repo))],
            "staged member checksum differs",
        )

    with (
        claw.modules["locks"]
        .LockManager()
        .lock("mediaingredientmech", "reviewed material vocabulary: " + source_role)
    ):
        native.require(
            native.git("rev-parse", "HEAD").decode().strip() == head
            and load_registry(repo) == current
            and not native.git("status", "--short", "--", "data", "mappings"),
            "native inputs changed under lease",
        )
        locked_plan = allocate_ids(
            current,
            {
                str(path): {k: v for k, v in rec.items() if k != "mim_id"} if is_new else rec
                for path, (rec, is_new, _) in plans.items()
            },
            minted_on=when[:10],
        )
        native.require(locked_plan == plan, "registry allocation changed under lease")
        transaction = claw.modules["transaction"].ValidatedWriteTransaction(
            repo, validator=validator, journal_dir=repo / ".temp/reaction-chemical-intake/journals"
        )
        for path, raw in outputs.items():
            transaction.stage(path, raw.decode())
        transaction.commit(apply=False)
        if approved:
            transaction.commit(apply=True)
            native.require(
                all(native.file_sha(repo / p) == digests[str(p)] for p in outputs)
                and (repo / native.LIFECYCLE_PATH).read_bytes() == originals[native.LIFECYCLE_PATH],
                "physical native readback differs",
            )
            validate_history(repo, baseline)
    return result


def check_snapshot(head, commit):
    native.require(
        native.git("merge-base", commit, head).decode().strip() == commit,
        "verified canary is not an ancestor",
    )
    for name in ("data", "mappings"):
        native.require(
            native.git("rev-parse", f"{head}:{name}")
            == native.git("rev-parse", f"{commit}:{name}"),
            "native data changed since verified canary",
        )


def check_prior(path, head, row):
    """Check the immutable one-owner write before skipping its already allocated source."""
    native.require(
        path and native.file_sha(path) == CANARY_RECEIPT, "original canary receipt required"
    )
    check_snapshot(head, CANARY_COMMIT)
    receipt = json.loads(path.read_bytes())
    native.require(
        receipt["canary_row_sha256"] == digest_json(row), "original canary scope changed"
    )
    member = receipt["members"][CANARY]
    native.require(
        member["mim_id"] == "MIM:0003444"
        and member["owner_sha256"] == receipt["draft_sha256"][member["owner_path"]],
        "original canary owner changed",
    )
    for name, expected in receipt["draft_sha256"].items():
        native.require(
            native.sha(native.git("show", f"{head}:{name}")) == expected,
            "persisted canary bytes changed",
        )
    return receipt


def check_existing(path, head, initial):
    """Verify the independently checked second native transaction and original owner coordinates."""
    native.require(
        path and native.file_sha(path) == EXISTING_RECEIPT,
        "original existing-owner receipt required",
    )
    check_snapshot(head, EXISTING_COMMIT)
    receipt = json.loads(path.read_bytes())
    member = receipt["members"][EXISTING]
    native.require(
        set(receipt["members"]) == {EXISTING}
        and member["mim_id"] == "MIM:0001502"
        and not member["new_owner"],
        "unexpected existing-owner canary",
    )
    for name, expected in receipt["draft_sha256"].items():
        native.require(
            native.sha(native.git("show", f"{head}:{name}")) == expected,
            "existing canary bytes changed",
        )
    original = initial["members"][CANARY]
    native.require(
        native.sha(native.git("show", f"{head}:{original['owner_path']}"))
        == original["owner_sha256"],
        "first native owner changed during existing selection",
    )
    for name in (str(native.SSSOM), str(native.REGISTRY_PATH)):
        native.require(
            receipt["draft_sha256"][name] == initial["draft_sha256"][name],
            "existing owner reminted or remapped",
        )
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("materials", "manifest", "chebi", "claw", "receipt"):
        p.add_argument("--" + n, type=Path, required=True)
    p.add_argument("--phase", choices=("canary", "existing", "full"), required=True)
    p.add_argument("--manifest-sha256", required=True)
    p.add_argument("--prior-canary", type=Path)
    p.add_argument("--existing-canary", type=Path)
    p.add_argument("--accept-dry-run", type=Path)
    a = p.parse_args()
    native.require(not a.receipt.exists(), "use a fresh receipt")
    rows, source = review_inputs(a)
    head = native.git("rev-parse", "HEAD").decode().strip()
    prior = None
    if a.phase == "canary":
        native.require(
            head == START and not a.prior_canary,
            "canary requires the verified 3,443-owner schema baseline",
        )
    elif a.phase == "existing":
        prior = check_prior(a.prior_canary, head, rows[CANARY])
    else:
        prior = check_prior(a.prior_canary, CANARY_COMMIT, rows[CANARY])
        check_existing(a.existing_canary, head, prior)
    approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
    when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
    result = apply_stage(a, rows, source, head, when, approved, prior)
    with a.receipt.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    print(
        result["state"],
        result["new_owners"],
        result["category_only_updates"],
        result["registry_count"],
    )


if __name__ == "__main__":
    main()
