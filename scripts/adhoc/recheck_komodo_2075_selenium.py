"""Compare the #1813 selenium source coordinates independently, 2026-12-09.

Reads immutable CultureMech/MIM Git objects and cached KOMODO/DSMZ source views.
Produces source identity, counts and digests only. No recipe or concentration is exported.
"""

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path

import yaml

CM = "13c710defa9eddf17dab531f40b915e449f68663"
MIM = "acdf08af9636b700d1d177fe8c191503621d2088"
SOURCE = "data/normalized_yaml/bacterial/trace_mineral_solution_medium_1003.yaml"


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(repo, rev, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", rev + ":" + path])


def normalize(text):
    return re.sub(r"[\s·.×()]", "", text.casefold())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--culturemech", type=Path, required=True)
    parser.add_argument("--mediadive", type=Path, required=True)
    parser.add_argument(
        "--check-unmatched-labels",
        action="store_true",
        help="Print only ingredient labels that the literal note comparison did not match",
    )
    args = parser.parse_args()
    cm = args.culturemech
    catalog_raw = (cm / "data/raw/komodo_web/komodo_web_media.json").read_bytes()
    medium_raw = (args.mediadive / "media_detailed.json").read_bytes()
    solution_raw = (args.mediadive / "solutions.json").read_bytes()
    require(
        digest(catalog_raw)
        == "e2ea8228c345fb95f169d0121f683d1fbd8bc16b6a26b56e602836c4c6025433"
        and digest(medium_raw)
        == "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81"
        and digest(solution_raw)
        == "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
        "different original provider snapshots",
    )
    cm_raw = blob(cm, CM, SOURCE)
    record = yaml.safe_load(cm_raw)
    (komodo,) = [r for r in json.loads(catalog_raw)["data"] if r["id"] == "2075"]
    require(
        komodo["name"] == "Trace mineral solution (medium 1003)"
        and komodo["is_submedium"]
        and record["id"] == "CultureMech:004352"
        and record["name"] == "trace_mineral_solution_medium_1003"
        and "komodo.medium:2075" in cm_raw.decode(),
        "KOMODO identity differs",
    )
    source = record["ingredients"][5]
    require(
        source["preferred_term"] == "Selenic acid"
        and "Se-acid; normalized here as Selenic acid" in source["notes"],
        "normalized name is not primary wording",
    )
    dsmz = json.loads(medium_raw)["1003"]
    require(
        dsmz["medium"]["source"] == "DSMZ" and dsmz["medium"]["id"] == 1003,
        "unexpected medium",
    )
    (stock,) = [s for s in dsmz["solutions"] if s["id"] == 2049]
    original = json.loads(solution_raw)["2049"]
    require(
        stock["recipe"] == original["recipe"]
        and stock["name"] == original["name"] == "Trace mineral solution (100x)",
        "stock differs across provider views",
    )
    (selenium,) = [
        (i, r) for i, r in enumerate(stock["recipe"], 1) if r["compound_id"] == 914
    ]
    position, row = selenium
    require(
        row["compound"] == "Se-acid" and row["recipe_order"] == 10,
        "provider coordinate differs",
    )
    # Match independently reported literal stock constituents to original provider notes.
    # Multiple note matches remain ambiguous. The output contains aggregate counts only.
    notes = [normalize(i.get("notes", "")) for i in record["ingredients"]]
    overlap = Counter()
    matched_notes = set()
    unmatched = []
    concentration_agreement = Counter()
    for ingredient in stock["recipe"]:
        name = normalize(ingredient["compound"])
        matches = [i for i, note in enumerate(notes) if name in note]
        overlap[len(matches)] += 1
        matched_notes.update(matches)
        if len(matches) == 1:
            stated = record["ingredients"][matches[0]]["concentration"]
            if (
                stated["unit"] == "G_PER_L"
                and stated.get("value") is not None
                and ingredient.get("g_l") is not None
            ):
                try:
                    equal = Decimal(str(stated["value"])) == Decimal(
                        str(ingredient["g_l"])
                    )
                except ArithmeticError as exc:
                    raise ValueError(
                        "non-numeric provider concentration in a matched ingredient"
                    ) from exc
                concentration_agreement["agree" if equal else "differ"] += 1
            else:
                concentration_agreement["not_comparable"] += 1
        if not matches:
            unmatched.append(ingredient["compound"])
    if args.check_unmatched_labels:
        print(
            json.dumps(
                {
                    "dsmz_unmatched_labels": unmatched,
                    "unpaired_culturemech_terms": [
                        i["preferred_term"]
                        for j, i in enumerate(record["ingredients"])
                        if j not in matched_notes
                    ],
                }
            )
        )
    require(
        concentration_agreement == {"agree": 12}
        and unmatched == ["Distilled water"]
        and {
            i["preferred_term"]
            for j, i in enumerate(record["ingredients"])
            if j not in matched_notes
        }
        == {"HCl", "H2O"},
        "declared constituent comparison differs",
    )
    owner_raw = blob(
        Path(__file__).resolve().parents[2],
        MIM,
        "data/ingredients/unmapped/Se-acid.yaml",
    )
    owner = yaml.safe_load(owner_raw)
    require(
        owner["mim_id"] == "MIM:0002901"
        and owner["preferred_term"] == "Se-acid"
        and owner["mapping_status"] == "UNMAPPED"
        and "source_id=mediadive.ingredient:914" in owner["notes"],
        "existing provider-specific MIM owner differs",
    )
    print(
        json.dumps(
            {
                "culturemech": record["id"],
                "komodo": 2075,
                "komodo_catalogue_dsmz_number": komodo["dsmz_medium_number"],
                "komodo_stock_names_medium": 1003,
                "dsmz_medium": 1003,
                "dsmz_solution": 2049,
                "dsmz_ingredient": 914,
                "dsmz_one_based_position": position,
                "dsmz_recipe_order": row["recipe_order"],
                "culturemech_ingredient_count": len(notes),
                "dsmz_ingredient_count": len(stock["recipe"]),
                "dsmz_literal_constituent_appearances_in_normalization_notes": dict(
                    overlap
                ),
                "matched_compound_concentrations": dict(concentration_agreement),
                "current_existing_owner": owner["mim_id"],
                "current_owner_sha256": digest(owner_raw),
                "culturemech_record_sha256": digest(cm_raw),
                "explicit_provider_to_provider_stock_id": False,
                "source_binding_added": False,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
