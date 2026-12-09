"""2026-12-08, #1646. Join independently reviewed material-ID evidence on original producer/source keys.

Write the private per-source table and a shareable counts-and-hashes summary. A
registration, historical decision or binding proposal never upgrades a source admission.
"""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from project_kgm_source_proposals import read_proposals

COVERAGE = "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78"
PROPOSALS = "a6a8f8ddd1bfeea52e25f50947c0443073f00bc8e55b5d824b915d6006026def"
HISTORY = "d13433daddd156a34f55bcd2f12dd66f1de4cdb53c63159b92638e1a0c9773ce"
CONTINUITY = "92a2df1a1f86bc3618961bd6cbe052da9e79d8c62f8bb852827cf936849f4b30"
BAC = "76c38a823f6fe2449a93f3022df94ef6f1444ce475ebd553bb57db81f38d83b8"
MED = "101871ab555eddcec50275e3927db2e8a633f78fc5f84cdee93749c85cf9dadc"
TWO = "2e6a9fa408eb15ebe8c78a633484cc39960ac4a21f9fd5da1fdde6b17548b75d"
DOSSIERS = "6edd8c5f43b2c36ced82870fce0796b6e544b310ae8f787335fd335a16ffed11"
POLYMER = "8bf277f0b6c6590d04eb83e30483be33b88c4f65766e85ce708b9ec94197aa22"
EMPIRICAL = "2e329df08e22eea816611d62388c167d0d11174fdf3b47b91c6a1a8f27714b5a"
ASSESSMENTS = "b92f5a6595d25fdcbf9997066bc236ad8dc2b190bcd68f23f09450fcef67cf9f"
READBACK_59 = "752a8eaff34e974ee5201e4d59b93363b202b9bed157400d9bcf08f8c4a43180"
PUBLISHED = "865c13d8e6be03144d555babcc4e916ba98eef68"
PENDING = "68bba8a68c79049e7602e4b10a12b1baf700d840"
FIELDS = (
    "producer",
    "source_id",
    "source_key_sha256",
    "material_scope",
    "original_roles",
    "coverage_row_sha256",
    "build_source_decision",
    "build_source_mim_id",
    "build_source_owner_current_sha256",
    "prior_candidate_mim_ids",
    "prior_withheld_mim_ids",
    "rhea_material_accession",
    "rhea_registered_mim_id",
    "rhea_registered_kgm_id",
    "rhea_owner_mapping_status",
    "rhea_current_owner_sha256",
    "rhea_role_sha256",
    "rhea_identity_sha256",
    "proposal_mim_id",
    "proposal_chebi_id",
    "proposal_source_row_sha256",
    "proposal_original_evidence_sha256",
    "proposal_catalogue_identity_sha256",
    "proposal_prior_owner_sha256",
    "proposal_published_owner_sha256",
    "proposal_current_owner_sha256",
    "proposal_owner_comparison",
    "empirical_registered_mim_id",
    "empirical_registered_chemical_id",
    "empirical_original_locator",
    "empirical_original_role",
    "empirical_scalar_line",
    "empirical_scalar_row_sha256",
    "empirical_source_evidence_sha256",
    "empirical_docket_sha256",
    "empirical_registration_revision",
    "empirical_registration_owner_sha256",
    "empirical_current_owner_sha256",
    "empirical_owner_comparison",
    "name_review_disposition",
    "name_review_case_sha256",
    "name_review_catalogue_sha256",
    "name_review_proposed_mim_id",
    "name_review_owner_sha256",
    "name_review_current_owner_sha256",
    "name_review_owner_comparison",
    "cm_historical_decision",
    "cm_decision_sha256",
    "cm_binding_row_sha256",
    "cm_historical_owner_mim_id",
    "cm_original_owner_sha256",
    "cm_reviewed_owner_sha256",
    "cm_material_review",
    "cm_current_owner_sha256",
    "cm_owner_comparison",
    "source_defined_draft_mim_id",
    "source_defined_case_receipt_sha256",
    "source_defined_identity_sha256",
    "source_defined_role_sha256",
    "source_defined_reviewed_owner_sha256",
    "source_defined_current_owner_sha256",
    "source_defined_owner_comparison",
)
HEX = re.compile(r"[0-9a-f]{64}")


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def load(path, checksum, kind):
    raw = path.read_bytes()
    ensure(HEX.fullmatch(checksum) and sha(raw) == checksum, f"Input SHA differs at {path.name}")
    return (
        list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"))
        if kind == "tsv"
        else json.loads(raw)
    )


def index(rows, column):
    out = {r[column]: r for r in rows}
    ensure(len(out) == len(rows), "Repeated material identity in " + column)
    return out


def compared(now, then):
    if not now:
        return "absent_on_current_donor"
    return "same_bytes" if now == then else "changed_since_review"


def empirical_registrations(top, revision, records, live):
    receipt = load(top / "empirical-73/receipt.json", EMPIRICAL, "json")
    ensure(
        receipt["current_revision"] == revision and receipt["source_binding_edges_created"] == 0,
        "Empirical receipt is for a different scope",
    )
    statements = load(top / "empirical-73/source-owners.tsv", receipt["rows_sha256"], "tsv")
    ensure(
        len(index(statements, "mim_id")) == receipt["owners"] == 73, "Empirical cohort incomplete"
    )
    original = {}
    original_path = "defined-substrate-batch/audit/readback.json"
    for path, pin, count in [
        (original_path, receipt["sources"][original_path], 14),
        ("second-cohort/native-complete-readback/readback.json", READBACK_59, 59),
    ]:
        audit = load(top / path, pin, "json")
        ensure(
            len(audit["owners"]) == count
            and not original.keys() & audit["owners"].keys()
            and audit["source_decisions_created"] == 0,
            "Empirical native audit changed",
        )
        original.update(audit["owners"])
    ensure(
        set(original) == {r["mim_id"] for r in statements},
        "Empirical stable owner population differs",
    )
    assessments = {
        (r["producer"], r["source_id"]): r
        for r in load(
            top / "structure-shortlist-qualified/source-assessments.tsv", ASSESSMENTS, "tsv"
        )
    }
    scalar = {}
    for src in ("source-inputs/other.tsv", "source-inputs/bacdive.tsv"):
        raw = (top / src).read_bytes()
        ensure(sha(raw) == receipt["sources"][src], "Wrong source chemistry projection")
        lines = raw.splitlines(keepends=True)
        rows = list(csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"))
        ensure(len(lines) == len(rows) + 1, "Multiline record in empirical scalar")
        scalar[src] = [(r, sha(line)) for r, line in zip(rows, lines[1:], strict=True)]
    for r in statements:
        key = r["producer"], r["source_id"]
        row = records[key]
        oid = r["mim_id"]
        target = r["target_id"]
        ensure(
            key[0] in {"bacdive", "Madin et al."} and not row["empirical_registered_mim_id"],
            "Repeated or unrelated empirical source",
        )
        pos = int(r["scalar_line"])
        ensure(pos >= 2, "Invalid material scalar position")
        source, line_pin = scalar[r["scalar_file"]][pos - 2]
        evidence = assessments[key]
        ensure(
            (source["producer"], source["source_id"], source["role"], source["target_id"], line_pin)
            == (*key, r["role"], target, r["scalar_row_sha256"])
            and r["role"] in json.loads(row["original_roles"]),
            "Empirical source position is not the original typed observation",
        )
        ensure(
            evidence["supplied_chebi"] == evidence["current_chebi"] == target
            and evidence["evidence_sha256"] == r["source_evidence_sha256"]
            and evidence["scope"]
            in {
                "provider_reported_test_material",
                "transformed_positive_material_endpoint",
                "catalog_typed_test_material",
            },
            "Empirical source evidence differs",
        )
        ensure(
            original[oid]["chebi"] == target
            and original[oid]["owner_sha256"] == r["registration_owner_sha256"]
            and live[oid]["native_record_sha256"] == r["owner_sha256"]
            and live[oid]["preferred_term"] == r["registered_label"]
            and live[oid]["mapping_status"] == "MAPPED",
            "Empirical native identity changed",
        )
        row.update(
            empirical_registered_mim_id=oid,
            empirical_registered_chemical_id=target,
            empirical_original_locator=r["original_locator"],
            empirical_original_role=r["original_role"],
            empirical_scalar_line=r["scalar_line"],
            empirical_scalar_row_sha256=line_pin,
            empirical_source_evidence_sha256=evidence["evidence_sha256"],
            empirical_docket_sha256=r["review_sha256"],
            empirical_registration_revision=r["registration_revision"],
            empirical_registration_owner_sha256=r["registration_owner_sha256"],
            empirical_current_owner_sha256=r["owner_sha256"],
            empirical_owner_comparison=compared(r["owner_sha256"], r["registration_owner_sha256"]),
        )
    return {
        "empirical_73_receipt": EMPIRICAL,
        "empirical_73_original_sources": receipt["rows_sha256"],
        "original_assessment": ASSESSMENTS,
        "empirical_14_native_readback": receipt["sources"][original_path],
        "empirical_59_native_readback": READBACK_59,
    }


def bacdive_dossiers(top, records, live, refs):
    source = top / "typed-substrate-triage"
    cases = index(load(source / "six-name-dossiers.json", DOSSIERS, "json")["cases"], "source_id")
    for sid, case in cases.items():
        row = records["bacdive", sid]
        decision = case["disposition"]
        proof = case["source_role_proof"]["catalog_material_projection_sha256"]
        ensure(HEX.fullmatch(proof), "BacDive name review lacks its original catalogue hash")
        row.update(
            name_review_disposition=decision,
            name_review_case_sha256=sha(canonical(case).encode()),
            name_review_catalogue_sha256=proof,
        )
        if decision == "PROPOSE_SOURCE_NAME_TO_EXISTING_OWNER":
            oid = case["mim_id"]
            ensure(
                oid in refs and not row["proposal_mim_id"],
                "Separate name proposal overlaps original 150 or lacks owner",
            )
            row.update(
                name_review_proposed_mim_id=oid,
                name_review_owner_sha256=case["owner_sha256"],
                name_review_current_owner_sha256=refs[oid],
                name_review_owner_comparison=compared(refs[oid], case["owner_sha256"]),
            )
    native = load(source / "native-polycarbonate-readback.json", POLYMER, "json")
    ensure(
        native["external_assertions_added"] == native["source_binding_edges_added"] == 0
        and len(native["owners"]) == 1,
        "Native BacDive registration scope changed",
    )
    for oid, case in native["owners"].items():
        sid = case["source_id"]
        row = records["bacdive", sid]
        ensure(
            case["source_material_id"] == sid
            and case["source_role"] in json.loads(row["original_roles"])
            and case["owner_sha256"] == refs[oid]
            and case["record_mapping_status"] == live[oid]["mapping_status"] == "UNMAPPED"
            and not case["inventory_categories"]
            and case["external_target"] is None
            and case["chebi_id"] is None
            and row["name_review_disposition"] == "PROPOSE_SOURCE_DEFINED_UNMAPPED_CLASS",
            "Invalid new source-local material registration",
        )
        row.update(
            source_defined_draft_mim_id=oid,
            source_defined_case_receipt_sha256=POLYMER,
            source_defined_identity_sha256=case["identity_evidence_sha256"],
            source_defined_role_sha256=case["source_evidence_sha256"],
            source_defined_reviewed_owner_sha256=case["owner_sha256"],
            source_defined_current_owner_sha256=refs[oid],
            source_defined_owner_comparison="same_bytes",
        )


def collect(a):
    top = a.run
    rhea = top / "rhea-reaction-only"
    short = a.revision[:8]
    catalog = rhea / ("registered-materials-" + short)
    cross = rhea / ("rhea-crosswalk-reviewed-" + short)
    mat = load(catalog / "readback.json", a.material_receipt, "json")
    native = load(
        catalog / "native-input-manifest.json", mat["native_input_manifest_sha256"], "json"
    )
    live = index(
        load(catalog / "registered-materials.tsv", mat["registered_materials_sha256"], "tsv"),
        "mim_id",
    )
    refs = {k: v["native_record_sha256"] for k, v in live.items()}
    ensure(
        refs == native["native_owner_sha256"] and native["mim_commit"] == a.revision,
        "Wrong permanent owner generation",
    )
    x = load(cross / "readback.json", a.crosswalk_receipt, "json")
    ensure(
        x["materials_sha256"] == mat["registered_materials_sha256"]
        and x["mim_commit"] == a.revision,
        "Mixed crosswalk generation",
    )
    rhea_ids = index(
        load(cross / "rhea-material-ids.tsv", x["crosswalk_sha256"], "tsv"), "source_key"
    )
    coverage = load(top / "coverage/material-coverage.tsv", COVERAGE, "tsv")
    records = {}
    for r in coverage:
        key = (r["producer"], r["source_id"])
        ensure(key not in records and all(key), "Invalid original producer/source key")
        row = dict.fromkeys(FIELDS, "")
        row.update(
            producer=key[0],
            source_id=key[1],
            source_key_sha256=sha(key[1].encode()),
            material_scope=r["source_scope"],
            original_roles=r["roles"],
            coverage_row_sha256=sha(canonical(r).encode()),
            build_source_decision=r["source_decision"],
            build_source_mim_id=r["verified_mim_id"],
            prior_candidate_mim_ids=r["candidate_mim_ids"],
            prior_withheld_mim_ids=r["withheld_mim_ids"],
        )
        if r["verified_mim_id"]:
            ensure(
                r["source_decision"] == "verified" and r["verified_mim_id"] in live,
                "Missing admitted source owner",
            )
            row["build_source_owner_current_sha256"] = refs[r["verified_mim_id"]]
        else:
            ensure(r["source_decision"] in {"open", "withheld"}, "Admitted source lacks owner")
        records[key] = row
    ensure(
        len(records) == 25271
        and Counter(r["build_source_decision"] for r in records.values())
        == {"verified": 9, "withheld": 1, "open": 25261},
        "Coverage changed",
    )
    ensure(
        set(rhea_ids) == {s for p, s in records if p == "Rhea"} and len(rhea_ids) == 15555,
        "Rhea coverage differs",
    )
    for sid, r in rhea_ids.items():
        oid = r["mim_id"]
        records["Rhea", sid]["rhea_material_accession"] = r["source_material_id"]
        if not oid:
            continue
        ensure(
            oid in live
            and r["kgm_id"] == live[oid]["kgm_id"]
            and r["mapping_status"] == live[oid]["mapping_status"]
            and r["native_record_sha256"] == refs[oid]
            and all(
                HEX.fullmatch(r[k]) for k in ("source_evidence_sha256", "identity_evidence_sha256")
            ),
            "Native Rhea links differ",
        )
        records["Rhea", sid].update(
            rhea_material_accession=r["source_material_id"],
            rhea_registered_mim_id=oid,
            rhea_registered_kgm_id=r["kgm_id"],
            rhea_owner_mapping_status=r["mapping_status"],
            rhea_current_owner_sha256=refs[oid],
            rhea_role_sha256=r["source_evidence_sha256"],
            rhea_identity_sha256=r["identity_evidence_sha256"],
        )
    ensure(
        sum(bool(r["mim_id"]) for r in rhea_ids.values()) == x["with_native_category_evidence"],
        "Wrong crosswalk extent",
    )

    bac = top / "bacdive-final-source-bindings"
    med = top / "mediadive-existing-owner-bindings/final-importable"
    prov = index(load(bac / "outcomes.json", BAC, "json"), "source_id")
    dsmz = index(load(med / "proposals.json", MED, "json"), "source_id")
    anchor = load(a.proposals, PROPOSALS, "tsv")
    cols = list(anchor[0])
    converted = sorted([*read_proposals(bac, "BacDive"), *read_proposals(med, "MediaDive")])
    ensure(
        sorted(tuple(r[k] for k in cols) for r in anchor) == converted and len(anchor) == 150,
        "Original proposed source digest set changed",
    )
    lookup = {(p, sha(s.encode())): s for p, s in records}
    for proposal in anchor:
        p = "bacdive" if proposal["producer"] == "BacDive" else proposal["producer"]
        sid = lookup[p, proposal["source_key_sha256"]]
        row = records[p, sid]
        oid = proposal["proposed_mim_id"]
        original = (prov if p == "bacdive" else dsmz)[sid]
        ensure(
            original["mim_id"] == oid and original["chebi_id"] == proposal["chebi_id"],
            "Original proposal owner differs",
        )
        if p == "bacdive":
            prev = original["owner_digests"][PENDING]
            older = original["owner_digests"][PUBLISHED]
            evidence = original["disposition_sha256"]
            cat = original["original_catalogue_identity_sha256"]
        else:
            prev = original["pending_owner_sha256"]
            older = original["published_owner_sha256"]
            evidence = original["decision_row_sha256"]
            cat = original["catalogue_row_sha256"]
        ensure(
            all(HEX.fullmatch(h) for h in (prev, older, evidence, cat)),
            "Unpinned proposal owner or source",
        )
        row.update(
            proposal_mim_id=oid,
            proposal_chebi_id=proposal["chebi_id"],
            proposal_source_row_sha256=proposal["source_proposal_sha256"],
            proposal_original_evidence_sha256=evidence,
            proposal_catalogue_identity_sha256=cat,
            proposal_prior_owner_sha256=prev,
            proposal_published_owner_sha256=older,
            proposal_current_owner_sha256=refs.get(oid, ""),
            proposal_owner_comparison=compared(refs.get(oid), prev),
        )

    hist = index(load(a.history, HISTORY, "tsv"), "combined_source_id")
    cm = index(load(top / "culturemech-material-continuity.tsv", CONTINUITY, "tsv"), "source_id")
    ensure(
        len(cm) == 623
        and set(hist) == {k for p, k in records if p == "CultureMech"}
        and len(hist) == 5007,
        "Historical case extent differs",
    )
    for sid, prior in hist.items():
        row = records["CultureMech", sid]
        decision = prior["old_disposition"]
        row.update(
            cm_historical_decision=decision,
            cm_decision_sha256=prior["binding_decision_sha256"],
            cm_binding_row_sha256=prior["binding_row_sha256"],
        )
        ensure(
            all(HEX.fullmatch(row[k]) for k in ("cm_decision_sha256", "cm_binding_row_sha256")),
            "Unpinned historical decision",
        )
        if sid not in cm:
            ensure(decision == "WITHHOLD", "Historical supported needs owner evidence")
            continue
        r = cm[sid]
        oid = r["mim_id"]
        old = r["native_owner_sha256"]
        ensure(
            decision == "SUPPORTED"
            and r["case_id"] == prior["case_id"]
            and r["historical_owner_sha256"] == prior["old_owner_sha256"],
            "Historical owner provenance differs",
        )
        row.update(
            cm_historical_owner_mim_id=oid,
            cm_original_owner_sha256=r["historical_owner_sha256"],
            cm_reviewed_owner_sha256=old,
            cm_material_review=r["status"],
            cm_current_owner_sha256=refs.get(oid, ""),
            cm_owner_comparison=compared(refs.get(oid), old)
            if oid
            else "no_owner_selected_in_continuity_review",
        )

    material = load(top / "mediadive-32/two-native-readback.json", TWO, "json")
    for sid, r in material["owners"].items():
        oid = r["mim_id"]
        row = records["MediaDive", sid]
        ensure(
            r["source_binding_decision"] is None and oid in refs,
            "DSMZ draft source admission was promoted",
        )
        row.update(
            source_defined_draft_mim_id=oid,
            source_defined_case_receipt_sha256=TWO,
            source_defined_reviewed_owner_sha256=r["owner_sha256"],
            source_defined_current_owner_sha256=refs[oid],
            source_defined_owner_comparison=compared(refs[oid], r["owner_sha256"]),
        )
    pins = {
        "coverage": COVERAGE,
        "registered_materials": mat["registered_materials_sha256"],
        "material_readback": a.material_receipt,
        "rhea_crosswalk": x["crosswalk_sha256"],
        "rhea_readback": a.crosswalk_receipt,
        "native_owner_manifest": mat["native_input_manifest_sha256"],
        "original_150_proposals": PROPOSALS,
        "original_bacdive": BAC,
        "original_mediadive": MED,
        "historical_source_cases": HISTORY,
        "historical_material_continuity": CONTINUITY,
        "two_source_defined_mediadive": TWO,
    }
    bacdive_dossiers(top, records, live, refs)
    pins.update(bacdive_name_dossiers=DOSSIERS, bacdive_source_defined_registration=POLYMER)
    pins.update(empirical_registrations(top, a.revision, records, live))
    return records, pins


def main(a):
    records, pins = collect(a)
    if a.only:
        records = {(a.only[0], a.only[1]): records[a.only[0], a.only[1]]}
    ordered = [records[k] for k in sorted(records)]
    a.out.mkdir(parents=True, exist_ok=False)
    path = a.out / "material-source-status.tsv"
    with path.open("x", encoding="utf-8", newline="") as dest:
        writer = csv.DictWriter(dest, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(ordered)
    digest = sha(path.read_bytes())
    ensure(load(path, digest, "tsv") == ordered, "Private table readback differed")
    if a.canary:
        can = json.loads((a.canary / "aggregate.json").read_bytes())
        one = load(a.canary / "material-source-status.tsv", can["source_table_sha256"], "tsv")
        ensure(
            len(one) == 1
            and can["native_revision"] == a.revision
            and one[0] == records[one[0]["producer"], one[0]["source_id"]],
            "Actual-source canary changed",
        )
    totals = defaultdict(Counter)
    for r in ordered:
        group = totals[r["producer"]]
        group["source_keys"] += 1
        group["build_source_" + r["build_source_decision"]] += 1
        if r["rhea_registered_mim_id"]:
            group["native_reaction_input_owner"] += 1
            group["reaction_owner_mapping_status_" + r["rhea_owner_mapping_status"]] += 1
        if r["proposal_mim_id"]:
            group["original_150_proposed_owner"] += 1
            group["proposal_owner_" + r["proposal_owner_comparison"]] += 1
        if r["empirical_registered_mim_id"]:
            group["empirical_registered_material"] += 1
            group["empirical_owner_" + r["empirical_owner_comparison"]] += 1
        if r["cm_historical_decision"]:
            group["historical_source_" + r["cm_historical_decision"]] += 1
        if r["cm_material_review"]:
            group[r["cm_material_review"]] += 1
            group[r["cm_material_review"] + "__" + r["cm_owner_comparison"]] += 1
        if r["source_defined_draft_mim_id"]:
            group["source_defined_native_registration"] += 1
            group["source_defined_owner_" + r["source_defined_owner_comparison"]] += 1
        if r["name_review_disposition"]:
            group[r["name_review_disposition"]] += 1
            if r["name_review_proposed_mim_id"]:
                group["name_proposal_owner_" + r["name_review_owner_comparison"]] += 1
    summary = {
        "scope": "Distinct original producer/source keys. Each evidence column retains its own admission scope. Native roles, historical decisions, binding proposals and draft registrations can overlap.",
        "source_keys": len(ordered),
        "native_revision": a.revision,
        "source_table_sha256": digest,
        "by_producer": dict(totals),
        "input_sha256": pins,
    }
    out = a.out / "aggregate.json"
    out.write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    ensure(json.loads(out.read_bytes()) == summary, "Aggregate readback differed")
    print(canonical({"keys": len(ordered), "table": digest, "aggregate": sha(out.read_bytes())}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("run", "history", "proposals", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    for key in ("revision", "crosswalk-receipt", "material-receipt"):
        p.add_argument("--" + key, required=True)
    p.add_argument("--only", nargs=2)
    p.add_argument("--canary", type=Path)
    main(p.parse_args())
