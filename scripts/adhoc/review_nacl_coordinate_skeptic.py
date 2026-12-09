"""Review one sodium chloride occurrence in both MediaDive views for MIM #1829, 2026-12-09.

Replay the original independent scientific review against the provider inventories,
registered owner, competing records and release partitions. See MIM #1853.
"""

import argparse
import io
import json
import subprocess
import tarfile
from collections import defaultdict
from pathlib import Path

import yaml
from review_distilled_water_coordinates_skeptic import digest, require, rr, sha, table

from mediaingredientmech.export import source_bindings

ROOT = Path(__file__).resolve().parents[2]
REQUEST = "reports/successor_sssom_20261208/mediadive-nacl-native/proposed-request.json"
TARGET = "e61c8636be511f328009ad47205523999a96f3498bd0287451f77ab030dab0b4"
HOLD = "0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1"
REVISION = "f44d85ed0eb0d8a63979a36eccab4f58c293bbb3"
FINISHED = "2026-12-09T12:40:49Z"
SAVED_REVIEW = "reviews/structured/20261209T124049Z-nacl-source-coordinate-skeptic/review.yaml"
OWNER = "MIM:0001837"
SELECTED = "mediadive.solution:171#recipe/3"
CATALOGUE = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"


def all_positions(raw, expected):
    originals = {}
    for key, parent in json.loads(raw["solutions"]).items():
        require(str(parent["id"]) == key, "different solution identity")
        for ordinal, row in enumerate(parent.get("recipe", []), 1):
            if row.get("compound_id") == 43:
                require(row["compound"] == "NaCl", "different ingredient")
                originals[(parent["id"], ordinal)] = parent, row
    embedded = defaultdict(list)
    for mid, medium in json.loads(raw["media_detailed"]).items():
        medium_hash = digest(medium)
        for slot, parent in enumerate(medium.get("solutions", [])):
            for ordinal, row in enumerate(parent.get("recipe", []), 1):
                key = parent["id"], ordinal
                if row.get("compound_id") != 43 and key not in originals:
                    continue
                require(originals.get(key) == (parent, row), "different material in original views")
                embedded[key].append([mid, slot, medium_hash])
                if key == (171, 3):
                    require(
                        mid == "101"
                        and len(medium["solutions"]) == 1
                        and medium["medium"]["name"].endswith("WITH NaCl")
                        and not medium["medium"].get("description")
                        and parent["name"] == "Main sol. 101"
                        and not any(parent.get(k) for k in ("steps", "equipment"))
                        and not any(
                            row.get(k)
                            for k in ("attribute", "condition", "optional", "solution_id")
                        )
                        and row["unit"] == "g"
                        and all(not r.get("solution_id") for r in parent["recipe"])
                        and any(r.get("compound_id") not in (None, 43) for r in parent["recipe"]),
                        "selected material or enclosing scope differs",
                    )
    require(
        set(originals) == set(embedded)
        and len(originals) == 1654
        and sum(map(len, embedded.values())) == 2170
        and len(embedded[171, 3]) == 1,
        "different complete source inventory",
    )
    observed = []
    for (solution, ordinal), (parent, row) in originals.items():
        locator = f"mediadive.solution:{solution}#recipe/{ordinal}"
        copies = sorted(embedded[solution, ordinal])
        context = {"original_solution_sha256": digest(parent), "medium_copies": copies}
        observed.append(
            {
                "coordinate": locator,
                "source_context_sha256": digest(context),
                "source_row_sha256": digest(row),
                "scope": "SELECTED" if locator == SELECTED else "OPEN",
                "medium_detail_copies": len(copies),
            }
        )
    require(
        sorted(observed, key=lambda r: r["coordinate"]) == expected,
        "coverage or open complement differs",
    )


def inspect():
    inspection = source_bindings.inspect_candidates(ROOT, Path(REQUEST))
    (target,) = inspection["targets"]
    (payload,) = inspection["payloads"]
    require(
        digest(payload) == target["semantic_digest"]["sha256"] == TARGET
        and payload["owner_id"] == OWNER
        and payload["source_id"] == "mediadive.ingredient:43",
        "different target",
    )
    refs = {k: (v["path"], v["sha256"]) for k, v in payload["sources"].items()}
    refs["named_medium"] = (
        "data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml",
        "6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6",
    )
    refs["catalogue"] = (
        CATALOGUE,
        "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    )
    raw = {k: rr.read_bytes(ROOT, p) for k, (p, _) in refs.items()}
    require(all(sha(raw[k]) == h for k, (_, h) in refs.items()), "changed input")
    medium = yaml.safe_load(raw["named_medium"])
    require(
        (medium["mim_id"], medium["ingredient_type"]) == ("MIM:0002722", "NAMED_MEDIUM")
        and "NaCl medium" in medium["preferred_term"],
        "different named formulation",
    )
    (catalogue,) = [r for r in json.loads(raw["catalogue"])["data"] if r["id"] == 43]
    dictionary = json.loads(raw["compounds"])["43"]
    require(
        dictionary["compound"] == "NaCl"
        and dictionary["compound_id"] == 43
        and digest(dictionary) == payload["catalogue_row_sha256"]
        and (catalogue["name"], catalogue["formula"], catalogue["CAS-RN"], catalogue["ChEBI"])
        == ("NaCl", "ClNa", "7647-14-5", 26710),
        "different provider material",
    )
    all_positions(raw, payload["coverage"])
    owner = yaml.safe_load(raw["owner"])
    require(
        (
            owner["mim_id"],
            owner["preferred_term"],
            owner["ingredient_type"],
            owner["chemical_properties"]["cas_rn"],
        )
        == (OWNER, "NaCl", "SINGLE_INGREDIENT", "7647-14-5"),
        "different owner",
    )
    known = {"Sodium Chloride": "EXACT_SYNONYM", "1% Sodium Chloride": "RAW_TEXT"}
    require(
        all(
            any(r["synonym_text"] == k and r["synonym_type"] == v for r in owner["synonyms"])
            for k, v in known.items()
        ),
        "different scope warnings",
    )
    (record,) = [r for r in table(raw["registry"]) if r["mim_id"] == OWNER]
    require(
        record["status"] == "active"
        and not record["replaced_by"]
        and not any(r["mim_id"] == OWNER for r in table(raw["lifecycle"])),
        "different lifecycle",
    )
    choices = (
        subprocess.check_output(
            [
                "git",
                "grep",
                "-l",
                "-E",
                "^identifier: CHEBI:26710$|^preferred_term: (NaCl|Sodium [Cc]hloride|sodium chloride)$",
                REVISION,
                "--",
                "data/ingredients",
            ],
            cwd=ROOT,
        )
        .decode()
        .splitlines()
    )
    require(choices == [REVISION + ":" + refs["owner"][0]], "competing native owner of plain salt")
    for filename, identifier, label in (
        ("Naclo3.yaml", "MIM:0001838", "NaClO3"),
        ("Artificial_seawater.yaml", "MIM:0000387", "Artificial seawater"),
    ):
        other = yaml.safe_load(
            subprocess.check_output(
                ["git", "show", REVISION + ":data/ingredients/mapped/" + filename], cwd=ROOT
            )
        )
        require(
            (other["mim_id"], other["preferred_term"]) == (identifier, label),
            "different alternate material",
        )
    canonical = list(table(raw["canonical"]))[2047]
    reviewed = json.loads(raw["mapping_review"])["decisions"][2047]
    require(
        digest(canonical) == HOLD == reviewed["row_sha256"]
        and reviewed["source_position"] == 2048
        and reviewed["disposition"] == "WITHHOLD",
        "different final review",
    )
    with tarfile.open(fileobj=io.BytesIO(raw["archive"]), mode="r:gz") as archive:

        def assertions(name):
            return [
                r
                for r in table(archive.extractfile(name).read())
                if r["subject_id"] == OWNER and r["object_id"] == "CHEBI:26710"
            ]

        (held,) = assertions("withheld_mappings.sssom.tsv")
        (decision,) = assertions("mapping-dispositions.tsv")
        require(
            held == canonical
            and "1% Sodium Chloride" in held["other"]
            and "Fisher" in held["other"]
            and not assertions("ingredient_mappings.sssom.tsv")
            and decision["row_sha256"] == HOLD
            and decision["disposition"] == "WITHHOLD",
            "different archive",
        )
    return inspection, refs


def review(inspection, refs):
    (target,) = inspection["targets"]
    finished = FINISHED
    facts = {
        "solutions": (
            "primary_source",
            "The third numbered ingredient of solution 171 is the measured constituent NaCl. Its row has no supplied-form qualification.",
        ),
        "media_detailed": (
            "primary_source",
            "The one embedded copy agrees on the entire parent and row. The medium title distinguishes agar or broth containing NaCl from the salt ingredient.",
        ),
        "compounds": ("database", "Native ingredient record 43 has the name NaCl."),
        "catalogue": (
            "database",
            "The original provider catalogue lists NaCl, formula ClNa and CAS 7647-14-5 under ingredient 43.",
        ),
        "owner": (
            "record_content",
            "MIM:0001837 names the single ingredient NaCl and records CAS 7647-14-5. The record separates its sodium chloride synonym from raw preparation and supplier labels.",
        ),
        "registry": ("authority", "The NaCl owner has an active permanent ID and no replacement."),
        "named_medium": (
            "record_content",
            "MIM:0002722 is a complete named NaCl medium. Its name does not identify the incoming salt constituent.",
        ),
        "lifecycle": ("authority", "The selected ID has no redirect."),
        "canonical": (
            "record_content",
            "Whole row 2048 contains concentration and supplier label tokens alongside the proposed external relation.",
        ),
        "mapping_review": ("prior_review", "The final canonical owner review withholds row 2048."),
        "archive": (
            "authority",
            "The complete held row has SHA-256 "
            + HOLD
            + " and the supported partition contains zero MIM:0001837 to CHEBI:26710 rows.",
        ),
    }
    evidence = [
        {
            "evidence_id": k,
            "kind": kind,
            "reference": refs[k][0],
            "snapshot_sha256": refs[k][1],
            "support": "supports",
            "accessed_at": finished,
            "summary": detail,
        }
        for k, (kind, detail) in facts.items()
    ]
    for key, filename, detail in (
        (
            "chlorate",
            "Naclo3.yaml",
            "MIM:0001838 is sodium chlorate, whose formula includes three oxygens.",
        ),
        (
            "seawater",
            "Artificial_seawater.yaml",
            "MIM:0000387 describes artificial seawater, a multi-constituent material.",
        ),
    ):
        path = "data/ingredients/mapped/" + filename
        evidence.append(
            {
                "evidence_id": key,
                "kind": "record_content",
                "reference": "https://github.com/CultureBotAI/MediaIngredientMech/blob/"
                + REVISION
                + "/"
                + path,
                "snapshot_sha256": sha(
                    subprocess.check_output(["git", "show", REVISION + ":" + path], cwd=ROOT)
                ),
                "accessed_at": finished,
                "support": "supports",
                "summary": detail,
            }
        )
    ids = [item["evidence_id"] for item in evidence]
    checks = [
        (
            "population",
            "Independently reconstruct both provider inventories",
            ["solutions", "media_detailed", "compounds"],
            "All 1,654 original positions and 2,170 embedded copies agree. The sole selected occurrence has one embedded copy; 1,653 positions remain open.",
        ),
        (
            "identity",
            "Compare plain material with preparations and alternative owners",
            [
                "solutions",
                "media_detailed",
                "owner",
                "catalogue",
                "chlorate",
                "seawater",
                "named_medium",
                "registry",
                "lifecycle",
            ],
            "The supplied constituent is plain sodium chloride. The enclosing mixture, sodium chlorate, saline concentration and supplier preparations have different scopes.",
        ),
        (
            "archive",
            "Read the canonical row, decision and original archive",
            ["canonical", "mapping_review", "archive"],
            "The external exact assertion at 2048 remains wholly withheld, including preparation and procurement labels.",
        ),
    ]
    dims = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "One incoming ingredient at the specified ordinal.",
            ["solutions", "media_detailed"],
        ),
        (
            "source_remainder",
            "OPEN",
            "The other 1,653 originals have not received this decision.",
            ["solutions", "media_detailed"],
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "Keep the complete external relation and its aliases held.",
            ["canonical", "mapping_review", "archive"],
        ),
        (
            "source_identity_disposition",
            "same_material",
            "The source constituent and permanent owner identify the same plain sodium chloride material.",
            ["solutions", "owner", "catalogue"],
        ),
    ]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "") + "-nacl-source-coordinate-skeptic",
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "record",
        "title": "Independent sodium chloride source-coordinate review",
        "started_at": "2026-12-09T12:38:00Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/release_state, source identity reviewer",
            "kind": "agent",
            "independence": "independent",
            "independence_basis": "I previously reviewed the provisional graph canary. I independently reopened both source views, the native owner and archive for this vote, and did not write the proposal or the primary assessment.",
        },
        "skill": "lbnl-mech-record-review, source identity",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support MIM:0001837 for the single listed NaCl constituent.",
        "summary": "Both original views identify plain sodium chloride. The ordinal is a constituent of an enclosing mixture and agrees with the registered single-ingredient owner.",
        "source": rr.inspect_source(ROOT, [target], [p for p, _ in refs.values()])["source"],
        "scope": {
            "description": "One specified source-coordinate identity.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": ["coordinate-cohort"],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": k,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": ["coordinate-cohort"],
                "evidence_ids": keys,
                "summary": detail,
            }
            for k, name, keys, detail in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Plain sodium chloride supplied as one medium constituent",
                "outcome": "supported",
                "target_ids": ["coordinate-cohort"],
                "evidence_ids": ids,
                "dimensions": [
                    {"name": k, "value": value, "definition": detail, "evidence_ids": keys}
                    for k, value, detail, keys in dims
                ],
                "summary": "The material at mediadive.solution:171#recipe/3 warrants the registered plain NaCl ID MIM:0001837.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "The decision concerns the original constituent only. Salt purity, commercial grade, the parent mixture, other positions and KGM production approval require separate evidence."
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1829",
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1831",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true", help="Legacy invocation of read-only replay.")
    parser.parse_args()
    inspection, refs = inspect()
    report = review(inspection, refs)
    schema = ROOT / "schema/record_review.yaml"
    # Compare all freshly inspected bytes and scientific content under the
    # original author's timestamp and revision. Never mint a new review on replay.
    report["source"]["git_revision"] = REVISION
    saved = rr.read_review(ROOT, SAVED_REVIEW, schema)
    require(saved == report, "saved scientific review or original inputs differ")
    signed_request = Path(REQUEST).with_name("reviewed-request.json")
    inputs, request = source_bindings._request_inputs(ROOT, signed_request)
    ref = request["skeptic"]
    require(ref["path"] == SAVED_REVIEW, "signed request selects a different scientific vote")
    payload, target = source_bindings.coordinates.prepare(
        inputs, request, source_bindings._table, source_bindings._sssom_rows
    )
    source_bindings._require_capture().bind(inputs)
    inputs.read(SAVED_REVIEW, ref["sha256"])
    inputs.read(str(Path(SAVED_REVIEW).with_name("review.md")), ref["markdown_sha256"])
    result = source_bindings._assessment(
        inputs,
        source_bindings._native(inputs),
        {key: ref[key] for key in ("path", "target_id", "assessment_id")},
        payload,
        inspection["inputs"],
        coordinate_target=target,
    )
    inputs.recheck()
    require(
        result["supported"] and result["reviewer"]["independence"] == "independent",
        "native skeptical vote refused",
    )
    print("Replayed the original independent scientific vote:", SAVED_REVIEW)
