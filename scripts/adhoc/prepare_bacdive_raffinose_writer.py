"""Freeze raffinose writer inputs from MIM #1946 and KG #2128, 2026-12-09.

Inputs: original catalogue, current owner, retained mapping decision and native
project. Output: material-only pins for one writer canary/cohort; no admission.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import yaml

from scripts.adhoc.inventory_bacdive_typed_materials_131 import (
    CAT_SHA,
    RAW_SHA,
    ROOT,
    canonical,
    file_sha,
    git,
    require,
    sha,
    tsv,
    write,
)

KG_REV = "e98807d982bc0a5dfaaafe5097764d66935ebf8b"
OWNER_REV = "783620bbf7b891aca8e849891b40f255c98f6e98"
OWNER = "data/ingredients/mapped/Raffinose.yaml"
INVENTORY_REV = "c24a6899bd75708476030a1a54552fb14b501d13"
KEY, MIM, TARGET = "bacdive.material-label:raffinose", "MIM:0002181", "CHEBI:16634"


def main(args):
    inventory = {}
    for name, expected in {"selection.json": "3f84bbfe7d38f2570d26b85340e6bce0f5e78d6889b0ff73730983bbe50b1d9c",
                           "cohort.json": "bf515ff8ba64791723f6683b4eed5798682f29a21527d1a9f3bcd36690203c78"}.items():
        path = f"reports/bacdive_typed_inventory_131/{name}"
        raw = git(ROOT, "show", f"{INVENTORY_REV}:{path}")
        require((ROOT / path).read_bytes() == raw and sha(raw) == expected, "Different original inventory")
        inventory[name] = json.loads(raw)
    (fact,) = [m for m in inventory["selection.json"]["materials"] if m["source_key"] == KEY]
    (count,) = [m for m in inventory["cohort.json"]["materials"] if m["source_key"] == KEY]
    require(fact["native_chemical_id"] == TARGET and fact["proposed_mim_owner"] == MIM
            and count["counts"] == {"label_and_id": 17869, "label_only": 0, "native_id_only": 0}, "Different material scope")
    require(file_sha(args.catalogue) == CAT_SHA, "Original catalogue changed")
    original = json.loads(args.catalogue.read_bytes())["metabolites"][fact["catalogue_position_zero_based"]]
    identity = {key: original[key] for key in ("name", "chebi_id", "chebi_name", "pubchem_name", "pubchem_cid")}
    require(sha(canonical(identity)) == fact["catalogue_identity_sha256"], "Original catalogue identity changed")
    raw_owner = git(ROOT, "show", f"{OWNER_REV}:{OWNER}")
    require((ROOT / OWNER).read_bytes() == raw_owner, "Current material owner changed")
    owner = yaml.safe_load(raw_owner)
    require(owner["mim_id"] == MIM and owner["identifier"] == TARGET
            and owner["chemical_properties"]["cas_rn"] == "512-69-6"
            and owner["chemical_properties"]["molecular_formula"] == "C18H32O16", "Different maintained material")
    mapping_raw = git(ROOT, "show", f"{OWNER_REV}:mappings/ingredient_mappings.sssom.tsv")
    prior = json.loads(git(ROOT, "show", f"{OWNER_REV}:reports/successor_sssom_20261208/mapping-review.json"))
    require(sha(mapping_raw) == prior["source_sha256"], "Prior mapping evidence differs")
    mappings = tsv(b"\n".join(line for line in mapping_raw.splitlines() if not line.startswith(b"#")))
    ((position, mapping),) = [(i, row) for i, row in enumerate(mappings, 1)
                           if row["subject_id"] == MIM and row["object_id"] == TARGET and row["predicate_id"] == "skos:exactMatch"]
    decision = prior["decisions"][position - 1]
    require(decision["source_position"] == position and decision["disposition"] == "SUPPORTED"
            and decision["row_sha256"] == sha(canonical(mapping))
            and prior["record_inputs"][OWNER] == sha(raw_owner), "Existing owner/row support changed")
    require(git(args.kg, "rev-parse", "HEAD").decode().strip() == KG_REV, "Different native project revision")
    code_pins = {}
    for name in git(args.kg, "ls-tree", "-r", "--name-only", KG_REV, "--", "kg_microbe").decode().splitlines():
        if name.endswith(".py") or name.endswith(("prefixmap.json", "custom_curies.yaml")):
            raw = git(args.kg, "show", f"{KG_REV}:{name}")
            require((args.kg / name).read_bytes() == raw, "Native input changed")
            code_pins[name] = sha(raw)
    registry = yaml.safe_load((args.kg / "kg_microbe/transform_utils/custom_curies.yaml").read_bytes())
    prefixes = json.loads((args.kg / "kg_microbe/transform_utils/prefixmap.json").read_bytes())
    require("bacdive.material-label" not in registry and "bacdive.material-label" not in prefixes, "Namespace authority changed")
    result = {"profile": "raffinose-original-writer-inputs/v1", "inventory_revision": INVENTORY_REV,
              "inventory_cohort_sha256": "bf515ff8ba64791723f6683b4eed5798682f29a21527d1a9f3bcd36690203c78",
              "inventory_material": count, "catalogue_material": identity, "catalogue_sha256": CAT_SHA,
              "original_source_sha256": RAW_SHA, "owner_revision": OWNER_REV, "owner_path": OWNER,
              "owner_sha256": sha(raw_owner), "owner_chemical_properties": {
                  key: owner["chemical_properties"][key] for key in ("cas_rn", "molecular_formula", "inchi", "smiles")},
              "existing_exact_disposition": decision["disposition"], "existing_exact_position": position,
              "existing_exact_row_sha256": decision["row_sha256"], "mapping_sha256": sha(mapping_raw),
              "kg_revision": KG_REV, "native_input_sha256": code_pins,
              "namespace_authority": "unresolved_inventory_namespace", "accepted_source_bindings": 0,
              "scope": "Authenticates a frozen material selection and existing owner support, not a new external or source binding decision."}
    write(args.output, result)
    print(json.dumps({"output": str(args.output), "sha256": file_sha(args.output), "source_fields": 17869,
                      "owner_sha256": sha(raw_owner), "existing_exact_position": position}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("catalogue", "kg", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    main(parser.parse_args())
