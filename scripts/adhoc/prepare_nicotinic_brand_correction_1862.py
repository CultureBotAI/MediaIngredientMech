"""Prepare a reviewed-source correction candidate for the two tablet brand names.

MIM #1862, 2026-12-09. Validate the original DailyMed labels, the registered
owner and the row scope report. Write a proposed YAML and its evidence receipt
in a new directory. The original source inventory and release remain intact.
"""

import argparse
import copy
import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml
from review_nicotinic_acid_scope_1862 import OWNER, PINS, ROOT, pinned, require

from mediaingredientmech.curate.curation_event import record_curation_event
from mediaingredientmech.validation.write_validated import validate_ingredient

LABELS = {
    "Niacor": (
        "bf287412-160b-403f-8eb4-57f29a475902",
        "7676fcd11c8cc9ed09f3c50f264fcc343883266d51144b33054dabf72291c3e8",
    ),
    "Niaspan": (
        "ccc64ee7-f581-493b-b8c2-6147a0db197e",
        "db7224519fec0179c6ca59567c606b82b7e85656ecb5d8f097464da7129c778a",
    ),
}
STAMP = "2026-12-09T13:43:29+00:00"
SPL = {"s": "urn:hl7-org:v3"}


def label_evidence(path, name):
    set_id, digest = LABELS[name]
    doc = ET.fromstring(pinned(path, digest))
    require(
        doc.find("s:setId", SPL).get("root") == set_id
        and doc.find("s:versionNumber", SPL).get("value") == "1",
        "Wrong DailyMed label version",
    )
    formulations = []
    for product in doc.findall(".//s:manufacturedProduct/s:manufacturedProduct", SPL):
        if (product.findtext("s:name", namespaces=SPL) or "").casefold() != name.casefold():
            continue
        active, inactive = set(), set()
        for ingredient in product.findall("s:ingredient", SPL):
            ingredient_name = ingredient.findtext("s:ingredientSubstance/s:name", namespaces=SPL)
            role = ingredient.get("classCode", "")
            if role.startswith("ACTI"):
                active.add(ingredient_name)
            elif role == "IACT":
                inactive.add(ingredient_name)
        require(
            {v.casefold() for v in active} == {"niacin"} and inactive,
            "Unverified active or inactive ingredient",
        )
        formulations.append(
            {
                "dosage_form": product.find("s:formCode", SPL).get("displayName"),
                "active_ingredient": "niacin",
                "has_inactive_ingredients": True,
            }
        )
    require(bool(formulations), f"No original labeled {name} product")
    return {"set_id": set_id, "version": 1, "raw_xml_sha256": digest, "products": formulations}


def prepare(niacor, niaspan, destination):
    scope_sha = "3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030"
    scope = json.loads(
        pinned(ROOT / "reports/successor_sssom_20261208/row-2108-scope.json", scope_sha)
    )
    require(
        scope["owner_sha256"] == PINS[OWNER] and set(scope["product_labels"]) == set(LABELS),
        "Wrong scientific assessment inputs",
    )
    labels = {
        name: label_evidence(path, name)
        for name, path in (("Niacor", niacor), ("Niaspan", niaspan))
    }
    before = yaml.safe_load(pinned(ROOT / OWNER, PINS[OWNER]))
    after = copy.deepcopy(before)
    changed = []
    for synonym in after["synonyms"]:
        token = synonym["synonym_text"]
        if token in labels:
            require(synonym["synonym_type"] == "EXACT_SYNONYM", f"Unexpected scope for {token}")
            synonym["synonym_type"] = "REJECTED_LABEL"
            changed.append(token)
    require(sorted(changed) == sorted(labels), "Different owner brand membership")
    record_curation_event(
        after,
        curator="review_nicotinic_acid_scope_1862",
        action="REJECTED_FORMULATION_LABELS",
        changes="Niacor and Niaspan designate tablets containing niacin and inactive ingredients. Retained both source spellings as rejected exact ingredient labels. MIM #1862.",
        previous_status=before["mapping_status"],
        new_status=before["mapping_status"],
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=STAMP,
    )
    errors = validate_ingredient(
        after, schema_path=ROOT / "src/mediaingredientmech/schema/mediaingredientmech.yaml"
    )
    require(not errors, f"Invalid proposed ingredient: {errors}")
    raw = yaml.safe_dump(after, allow_unicode=True, sort_keys=False).encode()
    require(yaml.safe_load(raw) == after, "Proposed YAML does not round-trip")
    evidence = {
        "owner": OWNER,
        "mim_id": before["mim_id"],
        "before_sha256": PINS[OWNER],
        "row_scope_sha256": scope_sha,
        "proposed_yaml_sha256": hashlib.sha256(raw).hexdigest(),
        "product_labels": labels,
        "changed_fields": sorted(k for k in before if before[k] != after[k]),
        "rejected_labels": changed,
        "event": after["curation_history"][-1],
        "state": "proposed source correction",
        "new_release_decisions": 0,
        "source_bindings_added": 0,
    }
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "Nicotinic_Acid.yaml").write_bytes(raw)
    (destination / "source-correction.json").write_text(
        json.dumps(evidence, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("niacor", "niaspan", "destination"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    prepare(args.niacor, args.niaspan, args.destination)
