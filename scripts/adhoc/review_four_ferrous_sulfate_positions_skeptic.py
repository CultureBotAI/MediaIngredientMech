"""Verify four original ferrous sulfate heptahydrate coordinates for KG-Microbe #1985 (2026-12-09).

Read both provider views, the catalogue, candidate source evidence and MIM release. The
optional save produces an independent native ReviewAssessment with no private recipe text.
"""

import argparse
import io
import json
import tarfile
from collections import defaultdict
from pathlib import Path

import yaml
from review_distilled_water_coordinates_skeptic import digest, require, rr, sha, table

from mediaingredientmech.export import source_bindings

ROOT = Path(__file__).resolve().parents[2]
REQUEST = (
    "reports/successor_sssom_20261208/mediadive-ferrous-sulfate/proposed-coordinate-request.json"
)
TARGET = "24fb8887c55ca37a506c4197ff694db3fe9551155cbbb230fffb05bea3ba3e4d"
OWNER, CHEBI, LABEL = "MIM:0001089", "CHEBI:75836", "FeSO4 x 7 H2O"
CASES = {(1351, 9): "633", (3691, 6): "J64", (3725, 9): "J95", (3744, 6): "J109"}
SUPPORT = {
    "catalogue": (
        ".temp/ferrous-source/mediadive-catalog-download.json",
        "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    ),
    "duplicate": (
        "data/ingredients/mapped/Feso4_X_7h2o.yaml",
        "417fb42a7b8e26a5c6939f2c868192a868ab86ff82dc3a0a9440f90fd7088316",
    ),
}


def check_positions(raw, payload):
    """Independently join originals and embedded parents by solution and one-based ordinal."""
    compound = json.loads(raw["compounds"])["12"]
    require(
        compound["compound_id"] == 12
        and compound["compound"] == LABEL
        and digest(compound) == payload["catalogue_row_sha256"],
        "different material",
    )
    parent_rows = {}
    for key, parent in json.loads(raw["solutions"]).items():
        require(key == str(parent["id"]), "different parent identifier")
        for ordinal, row in enumerate(parent.get("recipe", []), 1):
            if row.get("compound_id") == 12:
                require(row["compound"] == LABEL, "conflicting material wording")
                parent_rows[(parent["id"], ordinal)] = parent, row
    details = defaultdict(list)
    for mid, medium in json.loads(raw["media_detailed"]).items():
        for slot, parent in enumerate(medium.get("solutions", [])):
            for ordinal, row in enumerate(parent.get("recipe", []), 1):
                key = (parent["id"], ordinal)
                if key not in parent_rows and row.get("compound_id") != 12:
                    continue
                require(
                    key in parent_rows and (parent, row) == parent_rows[key],
                    "original and embedded materials or parent contexts differ",
                )
                details[key].append([mid, slot, digest(medium)])
                if key in CASES:
                    require(
                        mid == CASES[key]
                        and len(medium["solutions"]) == 1
                        and not medium["medium"].get("description")
                        and all(not parent.get(k) for k in ("steps", "equipment"))
                        and all(not row.get(k) for k in ("attribute", "condition", "optional"))
                        and not any(item.get("solution_id") for item in parent["recipe"]),
                        "changed selected scope",
                    )
    require(
        len(details) == len(parent_rows) == 409
        and details.keys() == parent_rows.keys()
        and sum(map(len, details.values())) == 1058,
        "different original population",
    )
    rows = []
    for key, (parent, row) in parent_rows.items():
        context = {
            "original_solution_sha256": digest(parent),
            "medium_copies": sorted(details[key]),
        }
        if key in CASES:
            require(len(details[key]) == 1, "selected row has additional contexts")
        rows.append(
            {
                "coordinate": f"mediadive.solution:{key[0]}#recipe/{key[1]}",
                "source_row_sha256": digest(row),
                "source_context_sha256": digest(context),
                "medium_detail_copies": len(details[key]),
                "scope": "SELECTED" if key in CASES else "OPEN",
            }
        )
    require(
        sorted(rows, key=lambda r: r["coordinate"]) == payload["coverage"],
        "listed positions or 405-position complement differ",
    )


def inspect():
    require(
        rr.file_sha256(ROOT, REQUEST)
        == "c5b77c68cca875ad8c0a34fdd1b0a2b1e5609db256db3f61e8b09b85c0c2c07f",
        "different request",
    )
    inspection = source_bindings.inspect_candidates(ROOT, Path(REQUEST))
    (target,) = inspection["targets"]
    (payload,) = inspection["payloads"]
    require(
        target["semantic_digest"]["sha256"] == digest(payload) == TARGET
        and payload["source_id"] == "mediadive.ingredient:12"
        and payload["owner_id"] == OWNER,
        "different proposed source owner or coordinates",
    )
    refs = {role: (ref["path"], ref["sha256"]) for role, ref in payload["sources"].items()}
    refs.update(SUPPORT)
    raw = {role: rr.read_bytes(ROOT, path) for role, (path, _) in refs.items()}
    require(all(sha(raw[role]) == pin for role, (_, pin) in refs.items()), "changed evidence")
    check_positions(raw, payload)
    (entry,) = [r for r in json.loads(raw["catalogue"])["data"] if r["id"] == 12]
    require(
        (entry["name"], entry["formula"], entry["CAS-RN"], entry["ChEBI"])
        == (LABEL, "FeH14O11S", "7782-63-0", 75836),
        "different provider catalogue",
    )
    owner, other = (yaml.safe_load(raw[k]) for k in ("owner", "duplicate"))
    require(
        (owner["mim_id"], owner["preferred_term"], owner["identifier"], owner["mapping_status"])
        == (OWNER, LABEL, CHEBI, "MAPPED")
        and other["mim_id"] == "MIM:0001090"
        and other["mapping_status"] == "REJECTED"
        and any(h["action"] == "MERGED_INTO" for h in other["curation_history"]),
        "different owner",
    )
    identities = {OWNER, other["mim_id"]}
    require(
        {
            r["mim_id"]
            for r in table(raw["registry"])
            if r["status"] == "active" and not r["replaced_by"] and r["mim_id"] in identities
        }
        == identities
        and not any(r["mim_id"] in identities for r in table(raw["lifecycle"])),
        "different lifecycle",
    )
    with tarfile.open(fileobj=io.BytesIO(raw["archive"]), mode="r:gz") as archive:

        def target_rows(member):
            return [r for r in table(archive.extractfile(member).read()) if r["object_id"] == CHEBI]

        (supported,) = target_rows("ingredient_mappings.sssom.tsv")
        (decision,) = target_rows("mapping-dispositions.tsv")
        require(
            not target_rows("withheld_mappings.sssom.tsv")
            and supported["subject_id"] == OWNER
            and supported["predicate_id"] == "skos:exactMatch"
            and decision["disposition"] == "SUPPORTED"
            and decision["source_position"] == "1213"
            and decision["row_sha256"]
            == digest(supported)
            == "2b32692cdf3c24a6413e52bcee804f60a343114057deba3ad330bf4013d8ac05",
            "different archived owner-target relation",
        )
    return inspection, refs


def assessment(inspection, refs, finished):
    (target,) = inspection["targets"]
    target_ids = [target["target_id"]]
    meaning = {
        "solutions": (
            "primary_source",
            "Four numbered rows explicitly name ferrous sulfate with seven waters. The quantities describe constituent use within a medium.",
        ),
        "media_detailed": (
            "primary_source",
            "The enclosing media identify mixtures. Each of the four ingredients has one identical embedded parent, and none has an alternate supplied form.",
        ),
        "compounds": ("database", "Original ingredient 12 names the sulfate heptahydrate."),
        "catalogue": (
            "database",
            "The separate provider catalogue records formula FeH14O11S, CAS 7782-63-0 and ChEBI 75836 for source 12.",
        ),
        "owner": (
            "record_content",
            "The mapped native material is MIM:0001089 with the same seven-water ferrous sulfate wording.",
        ),
        "duplicate": (
            "record_content",
            "MIM:0001090 is a rejected spelling duplicate with a recorded merge into the correctly spaced material.",
        ),
        "registry": (
            "authority",
            "Both mints are active. The rejected scientific record remains distinguishable from the accepted owner.",
        ),
        "lifecycle": ("authority", "Neither mint has a lifecycle redirect in the frozen table."),
        "canonical": (
            "record_content",
            "The exact canonical sulfate heptahydrate statement is the basis of row 1213.",
        ),
        "mapping_review": (
            "prior_review",
            "The final whole-row review supports row 1213 for this owner and external identifier.",
        ),
        "archive": (
            "authority",
            "The supported table contains the owner-to-CHEBI:75836 exact relation once. The withheld table contains no assertion for that object.",
        ),
    }
    evidence = [
        {
            "evidence_id": key,
            "kind": kind,
            "reference": refs[key][0],
            "snapshot_sha256": refs[key][1],
            "accessed_at": finished,
            "support": "supports",
            "summary": detail,
        }
        for key, (kind, detail) in meaning.items()
    ]
    checks = [
        (
            "population",
            "Check original positions and all embedded copies",
            ["solutions", "media_detailed", "compounds"],
            "All 409 original positions and 1,058 copies agree. Four listed positions match the scope. The other 405 remain open.",
        ),
        (
            "material",
            "Check supplied salt, hydration and permanent owner",
            ["catalogue", "solutions", "owner", "duplicate", "registry", "lifecycle"],
            "The ferrous sulfate formula contains seven waters. No selected ingredient is an anhydrous salt, alternate hydrate or stock solution.",
        ),
        (
            "archive",
            "Check the separate archived mapping",
            ["canonical", "mapping_review", "archive"],
            "Position 1213 preserves the previously reviewed exact assertion from MIM:0001089 to CHEBI:75836.",
        ),
    ]
    dimensions = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Only the four original ingredient positions in the target digest.",
            ["solutions", "media_detailed"],
        ),
        (
            "source_remainder",
            "OPEN",
            "Leave the other 405 coordinates for review, including 40 with explicit attributes.",
            ["solutions", "media_detailed"],
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "Retain the archived external relation without making a new mapping decision.",
            ["archive", "mapping_review"],
        ),
        (
            "source_identity_disposition",
            "same_material",
            "The incoming constituent has the ferrous sulfate heptahydrate identity of the proposed permanent owner.",
            ["solutions", "catalogue", "owner"],
        ),
    ]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "") + "-four-ferrous-sulfate-skeptic",
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "record",
        "title": "Independent review of ferrous sulfate heptahydrate at four MediaDive coordinates",
        "started_at": "2026-12-09T10:21:19Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/release_state, source coordinate reviewer",
            "kind": "agent",
            "independence": "independent",
            "independence_basis": "I independently examined the original inventories and identified six simple contexts before the proposer selected these four. I recommended the first as a canary. I did not author the request, primary assessment, native producer or original MIM mapping.",
        },
        "skill": "lbnl-mech-record-review, source coordinate identity",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support MIM:0001089 for the incoming ferrous sulfate heptahydrate at the four listed positions.",
        "summary": "The source explicitly names the same hydrate at each position. The complete enclosing records, catalogue and active native owner agree on its supplied identity.",
        "source": rr.inspect_source(ROOT, [target], [path for path, _ in refs.values()])["source"],
        "scope": {
            "description": "The four enumerated incoming ingredient materials.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": target_ids,
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": key,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": target_ids,
                "evidence_ids": ids,
                "summary": detail,
            }
            for key, name, ids, detail in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Supplied chemical form at four provider coordinates",
                "outcome": "supported",
                "target_ids": target_ids,
                "evidence_ids": list(meaning),
                "dimensions": [
                    {"name": key, "value": value, "definition": detail, "evidence_ids": ids}
                    for key, value, detail, ids in dimensions
                ],
                "summary": "The four reviewed ingredients are ferrous sulfate heptahydrate. The permanent owner is MIM:0001089.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "The review covers the four listed incoming salts. The remaining source coordinates, parent mixtures, chemical purity and production release each require their own evidence."
        ],
        "links": [
            "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985",
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1832",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    inspection, refs = inspect()
    print(
        "Verified 409 coordinates, 1,058 embedded copies, four selected source materials and archived row 1213."
    )
    if args.save:
        report = assessment(inspection, refs, rr.utc_now())
        schema = ROOT / "schema/record_review.yaml"
        path = rr.save_review(ROOT, report, schema).relative_to(ROOT).as_posix()
        require(rr.read_review(ROOT, path, schema) == report, "saved native report differs")
        inputs, request = source_bindings._request_inputs(ROOT, Path(REQUEST))
        payload, target = source_bindings.coordinates.prepare(
            inputs, request, source_bindings._table, source_bindings._sssom_rows
        )
        source_bindings._require_capture().bind(inputs)
        for name in (path, str(Path(path).with_name("review.md"))):
            inputs.read(name)
        ref = {"path": path, "target_id": target["target_id"], "assessment_id": "disposition"}
        vote = source_bindings._assessment(
            inputs,
            source_bindings._native(inputs),
            ref,
            payload,
            inspection["inputs"],
            coordinate_target=target,
        )
        inputs.recheck()
        require(
            vote["supported"] and vote["reviewer"]["independence"] == "independent",
            "native vote refused",
        )
        print(path)


if __name__ == "__main__":
    main()
