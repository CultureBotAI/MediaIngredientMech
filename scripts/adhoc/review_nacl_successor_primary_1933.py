"""Capture and author the NaCl successor primary assessment for MIM #1933, 2026-12-09.

Reads the pinned proposal and authentic source bytes. Writes a private authored
native review draft and a material-only physical readback. No enrollment or votes
are inserted into the proposed request; the native saver is a separate operation.
"""

import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

from mediaingredientmech.export import source_bindings
from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
REPORT = "reports/nacl_open_source_cohort_20261209"
PIN = "e242e99cbb4697285269e4960db30cc2224527ef"
TARGET_SHA = "12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9"
CATALOGUE = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"
PARENT = "data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml"
HELPER = "scripts/adhoc/review_nacl_successor_primary_1933.py"
OUT = ROOT / ".temp/nacl-successor-primary"


def require(value, message):
    if not value:
        raise ValueError(message)


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Different persisted assessment input")


def main():
    request_path = f"{REPORT}/successor-request.json"
    request = json.loads((ROOT / request_path).read_bytes())
    require(
        request["primary"] is None and request["skeptic"] is None, "Proposal already selects votes"
    )
    inspection = source_bindings.inspect_candidates(ROOT, Path(request_path))
    stored = json.loads((ROOT / REPORT / "successor-inspection.json").read_bytes())
    require(inspection == stored, "Pinned native target has changed")
    (target,) = inspection["targets"]
    require(target["semantic_digest"]["sha256"] == TARGET_SHA, "Different scientific target")

    spec = importlib.util.spec_from_file_location(
        "native_review", ROOT / "scripts/record_review.py"
    )
    native = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(native)
    extra = [
        *inspection["inputs"],
        CATALOGUE,
        PARENT,
        request_path,
        f"{REPORT}/successor-inspection.json",
        f"{REPORT}/successor-summary.json",
        f"{REPORT}/plan-summary.json",
        "scripts/adhoc/prepare_nacl_open_source_cohort.py",
        "MAPPING_SEMANTICS.md",
        "src/mediaingredientmech/export/source_coordinates.py",
        "src/mediaingredientmech/export/source_bindings.py",
        HELPER,
    ]
    captured = native.inspect_source(ROOT, [target], extra)
    require(captured["source"]["git_revision"] == PIN, "Review is not based on the pinned proposal")
    hashes = {row["path"]: row["sha256"] for row in captured["source"]["inputs"]}
    sources = request["sources"]
    original = json.loads((ROOT / sources["solutions"]["path"]).read_bytes())
    all_rows = {
        f"mediadive.solution:{key}#recipe/{index}": row
        for key, parent in original.items()
        for index, row in enumerate(parent.get("recipe", []), 1)
        if row.get("compound_id") == 43
    }
    selected = request["selected_coordinates"]
    require(
        len(all_rows) == 1654 and len(set(selected)) == len(selected) == 1582,
        "Different population or selected group",
    )
    require("mediadive.solution:171#recipe/3" in selected, "Previously accepted position omitted")
    allowed = {
        "amount",
        "compound",
        "compound_id",
        "g_l",
        "mmol_l",
        "optional",
        "recipe_order",
        "unit",
        "attribute",
        "condition",
    }
    for key in selected:
        row = all_rows[key]
        require(
            type(row["compound_id"]) is int
            and row["compound"] == "NaCl"
            and row["unit"] == "g"
            and row["optional"] == 0
            and not row.get("attribute")
            and not row.get("condition")
            and set(row) <= allowed,
            "A selected original row has an unresolved material qualifier",
        )
    ledger = {r["coordinate"]: r for r in inspection["payloads"][0]["coverage"]}
    for key, row in all_rows.items():
        require(ledger[key]["source_row_sha256"] == payload_sha256(row), "Original row mismatch")
        require((ledger[key]["scope"] == "SELECTED") == (key in selected), "Selection mismatch")
    for context in json.loads((ROOT / sources["media_detailed"]["path"]).read_bytes()).values():
        for parent in context.get("solutions", []):
            if any(r.get("compound_id") == 43 for r in parent.get("recipe", [])):
                require(
                    payload_sha256(parent) == payload_sha256(original[str(parent["id"])]),
                    "Embedded original parent differs",
                )
    owner = yaml.safe_load((ROOT / sources["owner"]["path"]).read_bytes())
    require(
        (owner["mim_id"], owner["preferred_term"], owner["ingredient_type"])
        == ("MIM:0001837", "NaCl", "SINGLE_INGREDIENT"),
        "Different material owner",
    )
    require(
        owner["chemical_properties"]["cas_rn"] == "7647-14-5"
        and owner["chemical_properties"]["molecular_formula"] == "Cl.Na"
        and owner["chemical_properties"]["smiles"] == "[Cl-].[Na+]",
        "Owner chemical form differs",
    )
    catalogue = json.loads((ROOT / CATALOGUE).read_bytes())
    (catalogue_row,) = (row for row in catalogue["data"] if row["id"] == 43)
    require(
        (catalogue_row["name"], catalogue_row["CAS-RN"], catalogue_row["ChEBI"])
        == ("NaCl", "7647-14-5", 26710),
        "Provider chemical identity differs",
    )
    whole = yaml.safe_load((ROOT / PARENT).read_bytes())
    require(
        whole["mim_id"] == "MIM:0002722" and whole["ingredient_type"] == "NAMED_MEDIUM",
        "Named whole-material alternative differs",
    )
    held = inspection["payloads"][0]["final_mapping"]["owner_assertions"]
    require(
        held
        == [
            {
                "position": 2048,
                "sha256": "0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1",
                "predicate": "skos:exactMatch",
                "object": "CHEBI:26710",
                "disposition": "WITHHOLD",
            }
        ],
        "Original external hold differs",
    )
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y%m%dT%H%M%SZ")
    finished = now.isoformat(timespec="seconds").replace("+00:00", "Z")
    evidence = []

    def ev(key, kind, path, summary):
        evidence.append(
            {
                "evidence_id": key,
                "kind": kind,
                "reference": path,
                "snapshot_sha256": hashes[path],
                "accessed_at": finished,
                "support": "supports",
                "summary": summary,
            }
        )

    ev(
        "original",
        "primary_source",
        sources["solutions"]["path"],
        "All 1,582 selected original records specify provider material 43 as unqualified, nonoptional NaCl mass entries. All 1,654 original coordinates are accounted for by exact row and contextual digests.",
    )
    ev(
        "embedded",
        "primary_source",
        sources["media_detailed"]["path"],
        "Every embedded parent containing the source material equals the original canonical parent. The native reader reconciles every ingredient copy. No organism or performance claim is assessed.",
    )
    ev(
        "catalogue",
        "database",
        CATALOGUE,
        "The separately captured provider catalogue names ID 43 NaCl and assigns CAS 7647-14-5 and ChEBI 26710. This corroborates the explicit ingredient identity rather than authorizing a source-wide join.",
    )
    ev(
        "owner",
        "record_content",
        sources["owner"]["path"],
        "The maintained active MIM:0001837 record is a single ingredient named NaCl, with CAS 7647-14-5, Cl.Na formula and separate sodium/chloride ions. Its preparation-specific raw aliases are not used to broaden this identity.",
    )
    ev(
        "alternative",
        "record_content",
        PARENT,
        "MIM:0002722 is a named whole medium. A sodium-chloride constituent does not identify this complete multicomponent material.",
    )
    ev(
        "registry",
        "authority",
        sources["registry"]["path"],
        "The permanent MIM:0001837 mint identifies NaCl. The native source reader verifies its active lifecycle against both preserved ledgers.",
    )
    ev(
        "archive",
        "authority",
        sources["archive"]["path"],
        "Native archive replay retained exact row 2048 as WITHHOLD, including its complete original row digest. The proposed source binding changes no external assertion.",
    )
    ev(
        "partition",
        "record_content",
        f"{REPORT}/plan-summary.json",
        "The plan retains every original coordinate and explicit exclusion reasons. The successor includes 1,581 proposed additions and one freshly reassessed control, leaving 72 qualified entries open.",
    )
    ev(
        "request",
        "record_content",
        request_path,
        "The exact successor request contains 1,582 selected coordinates and two null review references. Earlier control-coordinate votes are not selected.",
    )
    ids = [item["evidence_id"] for item in evidence]
    checks = [
        (
            "identity",
            "Chemical and permanent-owner identity",
            ["original", "catalogue", "owner", "alternative", "registry"],
            "The supplied constituent is sodium chloride and corresponds to the active single-ingredient owner. Whole media and concentration-specific preparations are excluded from this conclusion.",
        ),
        (
            "scope",
            "Complete physical source and selected material scope",
            ["original", "embedded", "partition", "request"],
            "Reconstructed all 1,654 original positions and every embedded parent, then checked all 1,582 selected rows for the declared material qualifications. The 72 open entries receive no positive identity decision.",
        ),
        (
            "external",
            "Original external disposition retained",
            ["archive", "owner"],
            "The entire external exact row remains withheld. A permanent material binding is not approval of the owner's exported synonym payload or external relations.",
        ),
    ]
    dimensions = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Exactly the 1,582 selected coordinates of the pinned target, including a fresh assessment of the original control.",
            ["original", "embedded", "request"],
        ),
        (
            "source_remainder",
            "OPEN",
            "The 72 excluded original entries retain unresolved material qualifications.",
            ["partition"],
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "The original external archive and full-row WITHHOLD disposition remain unchanged.",
            ["archive"],
        ),
        (
            "source_identity_disposition",
            "same_material",
            "Each selected incoming sodium-chloride constituent identifies the permanent single-ingredient MIM owner.",
            ["original", "catalogue", "owner"],
        ),
    ]
    review = {
        "schema_version": "1.0.0",
        "review_id": f"{stamp}-nacl-successor-primary",
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "record",
        "title": "Primary material-identity assessment of the 1,582-coordinate NaCl successor",
        "started_at": "2026-12-09T20:22:07Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/xanthine_primary, NaCl successor primary reviewer",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "I authored this proposal and have now separately reread its pinned source population, exact native target, owner and exclusions. This is an identified primary self-review. A distinct independent skeptical review remains required.",
        },
        "skill": "lbnl-mech-record-review",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support the selected 1,582 coordinates as MIM:0001837; retain 72 OPEN entries and the original external WITHHOLD.",
        "summary": "The selected original and embedded records consistently identify sodium chloride as a constituent. Their explicit material names, provider catalogue identity and unqualified supplied-form fields support the permanent single-ingredient owner. This fresh review includes the old control but borrows none of its earlier votes.",
        "source": captured["source"],
        "scope": {
            "description": "One exact native cohort target comprising 1,582 selected original material coordinates within a complete 1,654-coordinate inventory. The 72-position complement is explicitly open.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [target["target_id"]],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": key,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": [target["target_id"]],
                "evidence_ids": supports,
                "summary": summary,
            }
            for key, name, supports, summary in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Material identity across the exact selected NaCl source cohort",
                "outcome": "supported",
                "target_ids": [target["target_id"]],
                "evidence_ids": ids,
                "dimensions": [
                    {
                        "name": name,
                        "value": value,
                        "definition": definition,
                        "evidence_ids": supports,
                    }
                    for name, value, definition, supports in dimensions
                ],
                "summary": "All selected positions support the same permanent sodium-chloride material owner. Qualified and otherwise excluded source entries remain open; external mapping authority is unchanged.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "This is the proposal author's primary self-review. It supplies no independent skeptical decision and cannot alone support source enrollment.",
            "The 72 excluded source entries are not adjudicated. Their original qualifiers remain in the frozen private evidence and open accounting.",
            "The external exact assertion remains WITHHOLD. Preparation-specific raw aliases, complete medium identities, organism associations and performance claims are not approved.",
            "Provider source declarations establish the reviewed material identity. They are not analytical verification of physical reagent lots or a claim about products formed after use.",
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1933",
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1932",
        ],
    }
    OUT.mkdir(parents=True, exist_ok=True)
    save(
        OUT / "physical-readback.json",
        {
            "source_git_revision": PIN,
            "target_sha256": TARGET_SHA,
            "original_positions": len(all_rows),
            "selected": len(selected),
            "proposed_additions": len(selected) - 1,
            "previous_control_reassessed": 1,
            "open": len(all_rows) - len(selected),
            "external_hold": held,
        },
    )
    save(OUT / "source-inspection.json", captured)
    native.validate_review(review, ROOT / "schema/record_review.yaml")
    with (OUT / "review.yaml").open("x") as stream:
        yaml.safe_dump(review, stream, sort_keys=False, allow_unicode=True)
    print(
        json.dumps(
            {
                "review_id": review["review_id"],
                "draft": str((OUT / "review.yaml").relative_to(ROOT)),
                "target_sha256": TARGET_SHA,
                "verdict": review["verdict"],
            }
        )
    )


if __name__ == "__main__":
    main()
