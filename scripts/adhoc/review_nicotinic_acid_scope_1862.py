"""Reopen the original and corrected row 2108 and classify its literal names.

MIM #1862, 2026-12-09. Read the #1729 trial, MIM owner and ledger, and the
frozen KG-Microbe ChEBI graph. Print one review input with the complete row.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import ijson
import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
OWNER = "data/ingredients/mapped/Nicotinic_Acid.yaml"
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
LEDGER = "reports/successor_sssom_20261208/canonical-preflight/proposed-corrections.tsv"
CHEBI = "31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71"
TRIAL = "00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b"
PINS = {
    OWNER: "29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb",
    CANONICAL: "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
    LEDGER: "030fae5093cb935dd9f46657da7e13c915866eca77e6d4987899215cedea3061",
}
TARGETS = {"CHEBI:15940", "CHEBI:32544", "CHEBI:17154"}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def pinned(path, expected):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f"Changed review input {path.name}")
    return raw


def read_authorities(path):
    selected = {}
    digest = hashlib.sha256()

    class AuthenticatedInput:
        def read(self, size=-1):
            raw = stream.read(size)
            digest.update(raw)
            return raw

    with path.open("rb") as stream:
        for node in ijson.items(AuthenticatedInput(), "graphs.item.nodes.item"):
            curie = node.get("id", "").rsplit("/", 1)[-1].replace("CHEBI_", "CHEBI:", 1)
            if curie in TARGETS:
                require(curie not in selected, f"Duplicate authority {curie}")
                selected[curie] = node
    require(digest.hexdigest() == CHEBI, "Changed ChEBI release")
    require(set(selected) == TARGETS, "Missing chemical authority")
    return selected


def names(node, text):
    return [
        {key: entry[key] for key in ("val", "pred", "synonymType") if key in entry}
        for entry in node["meta"].get("synonyms", [])
        if entry["val"].casefold() == text.casefold()
    ]


def structure(node):
    values = {
        item["pred"].rsplit("/", 1)[-1]: item["val"]
        for item in node["meta"]["basicPropertyValues"]
        if item["pred"].startswith("https://w3id.org/chemrof/")
    }
    return {
        key: values[key]
        for key in ("generalized_empirical_formula", "inchi_string", "inchi_key_string")
    }


def review(trial, chebi):
    local = {path: pinned(ROOT / path, expected) for path, expected in PINS.items()}
    original = read_sssom(ROOT / CANONICAL, content=local[CANONICAL])[2][2107]
    row = read_sssom(trial, content=pinned(trial, TRIAL))[2][2107]
    ledger = csv.DictReader(local[LEDGER].decode().splitlines(), delimiter="\t")
    (decision,) = [item for item in ledger if item["source_position"] == "2108"]
    owner = yaml.safe_load(local[OWNER])
    require(
        row_sha256(original) == decision["original_row_sha256"]
        and row_sha256(row) == decision["proposed_row_sha256"]
        and decision["reviewed_disposition"] == decision["proposed_disposition"] == "WITHHOLD"
        and decision["owner_sha256"] == PINS[OWNER]
        and decision["subject_id"] == row["subject_id"] == owner["mim_id"] == "MIM:0001893"
        and decision["object_id"] == row["object_id"] == owner["identifier"] == "CHEBI:15940"
        and decision["predicate_id"] == row["predicate_id"] == "skos:exactMatch",
        "Wrong complete row, decision or owner",
    )
    old_names = original["other"].split("|")
    require(
        old_names.count("Nicotinate") == 1
        and json.loads(decision["removed_tokens"]) == ["Nicotinate"],
        "Expected one original rejected base name",
    )
    require(
        dict(original, other="|".join(n for n in old_names if n != "Nicotinate")) == row,
        "Unexpected change to the corrected assertion",
    )
    nodes = read_authorities(chebi)
    acid, base, amide = (nodes[curie] for curie in ("CHEBI:15940", "CHEBI:32544", "CHEBI:17154"))
    chemicals = {curie: {"label": node["lbl"], **structure(node)} for curie, node in nodes.items()}
    require(
        structure(acid)["inchi_string"] == owner["chemical_properties"]["inchi"]
        and len({node["inchi_key_string"] for node in chemicals.values()}) == 3,
        "Neutral owner structure or chemical distinction changed",
    )
    native_names = {item["synonym_text"]: item["synonym_type"] for item in owner["synonyms"]}
    require(
        native_names["Nicotinate"] == "REJECTED_LABEL" and base["lbl"].casefold() == "nicotinate",
        "Conjugate-base review no longer applies",
    )
    assessment = []
    for token in row["other"].split("|"):
        assessment.append(
            {
                "literal": token,
                "owner_synonym_type": native_names.get(token),
                "acid_authority": names(acid, token),
                "amide_authority": names(amide, token),
            }
        )
    for brand in ("Niacor", "Niaspan"):
        require(
            native_names.get(brand) == "EXACT_SYNONYM"
            and brand in row["other"].split("|")
            and any(
                item["pred"].endswith("hasRelatedSynonym")
                and item.get("synonymType", "").endswith("BRAND_NAME")
                for item in names(acid, brand)
            ),
            f"Brand scope differs for {brand}",
        )
    require(names(acid, "niacin") and names(amide, "niacin"), "Expected overlap across vitamers")
    # A minimal proposal for fresh review. Related names can still have value
    # in the native record. This row carries a single unambiguous exact name.
    systematic_names = [
        item["literal"]
        for item in assessment
        if any(
            scope["pred"] == "hasExactSynonym"
            and scope.get("synonymType", "").endswith("/IUPAC_NAME")
            for scope in item["acid_authority"]
        )
        and not item["amide_authority"]
    ]
    require(systematic_names == ["pyridine-3-carboxylic acid"], "Different exact systematic names")
    proposal = dict(row, other=systematic_names[0], validation_method="")
    return {
        "position": 2108,
        "owner": OWNER,
        "owner_sha256": PINS[OWNER],
        "input_sha256": {**PINS, "trial": TRIAL, "chebi_graph": CHEBI},
        "original_row_sha256": row_sha256(original),
        "corrected_row_sha256": row_sha256(row),
        "corrected_row": row,
        "disposition_of_submitted_row": "WITHHOLD",
        "chemicals": chemicals,
        "removed": ["Nicotinate"],
        "remaining_names": assessment,
        "proposed_for_fresh_review": {"row": proposal, "row_sha256": row_sha256(proposal)},
        "product_labels": {
            "Niacor": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bf287412-160b-403f-8eb4-57f29a475902",
            "Niaspan": "https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ccc64ee7-f581-493b-b8c2-6147a0db197e",
        },
        "source_bindings_added": 0,
        "new_supported_mappings": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trial", type=Path)
    parser.add_argument("chebi", type=Path)
    args = parser.parse_args()
    print(json.dumps(review(args.trial, args.chebi), ensure_ascii=False, sort_keys=True, indent=2))
