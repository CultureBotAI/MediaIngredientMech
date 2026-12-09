#!/usr/bin/env python3
"""Compare the actual third M5 capture with M1 and both earlier witnesses (#1914).

2026-12-09. Inputs: committed M5 witness files and the immutable #1917 M1
capture in Git. Output: compact engineering JSON. No witness or state is edited.
"""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = "reports/successor_sssom_20261208/qualified-seven-cas-1879"
NEW_PATH = DIRECTORY + "/m5-composed-operator.json"
NEW_SHA = "f9b400e184773bb51430670df45a08e7279ccbf6849d0fd14c49acd44012a577"
M1_REVISION = "2d1b23fcd095d841ce00751044e437b6736b4ab1"
M1_PATH = "reports/successor_sssom_20261208/composed-qualified-operator/source-publication-capture.json"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


raw = (ROOT / NEW_PATH).read_bytes()
assert sha(raw) == NEW_SHA
selected = json.loads(raw)
historical_pins = {
    "reports/successor_sssom_20261208/qualified-operator-1871/m5-operator.json": "dbf7c77c081ef79c7f5a5601ab2c521a59ea0e532aa40dfb48587614e1621ac4",
    DIRECTORY + "/m5-repaired-operator.json": "15891835ed20173cc22be564f6c0c1c02786e2ec28d57d2a7aa45de9014366ab",
}
historical = {}
for path, pin in historical_pins.items():
    prior_revision = "f535f80ba73dd1c82a0ac8bc6d6a5f8b97d510d1" if path.endswith("/m5-operator.json") else "17c338f1860a68670288bd88344bb026408f9c9e"
    prior = subprocess.check_output(["git", "--no-replace-objects", "-C", str(ROOT), "show", prior_revision + ":" + path])
    assert sha(prior) == pin
    if (ROOT / path).exists():
        assert (ROOT / path).read_bytes() == prior
    historical[path] = json.loads(prior)
m1_raw = subprocess.check_output(["git", "--no-replace-objects", "-C", str(ROOT), "show", M1_REVISION + ":" + M1_PATH])
assert sha(m1_raw) == "a69e373af456355cbdff88c3023827b4ff857b9db962f03389142dd7913d2bc9"
m1 = json.loads(m1_raw)
assert selected["operator_revision"] == m1["operator_revision"] == "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
assert len(selected["source_files"]) == 50 and len(selected["publication_files"]) == 53
for field in ("source_files", "publication_files"):
    assert selected[field] == m1[field]
assert all(selected["runtime"] == prior["runtime"] for prior in historical.values())
assert selected["runtime"]["python"] == "3.13.2"
repaired = historical[DIRECTORY + "/m5-repaired-operator.json"]
assert set(selected["publication_files"]) == set(repaired["publication_files"])
changes = {
    path: {"e160": old, "a385": selected["publication_files"][path]}
    for path, old in repaired["publication_files"].items()
    if old != selected["publication_files"][path]
}
assert set(changes) == {
    "docs/EXPANDED_SOURCE_CORRECTION.md",
    "src/mediaingredientmech/curate/expanded_source_qualification.py",
    "src/mediaingredientmech/curate/qualified_correction_producer.py",
    "src/mediaingredientmech/curate/stable_sssom_publication.py",
}
preflights = {}
for label in ("canary", "full"):
    output_path = DIRECTORY + f"/composed-m5-{label}.json"
    output_raw = (ROOT / output_path).read_bytes()
    current = json.loads(output_raw)
    prior = json.loads((ROOT / DIRECTORY / f"repaired-m5-{label}.json").read_bytes())
    assert current["operator_revision"] == selected["operator_revision"]
    assert current["operator_witness_sha256"] == NEW_SHA
    excluded = {"operator_revision", "operator_witness_sha256"}
    assert {k: v for k, v in current.items() if k not in excluded} == {k: v for k, v in prior.items() if k not in excluded}
    assert current["bound_claims_written"] is current["scientific_approval_added"] is False
    positions = [item["position"] for item in current["diagnostics"]]
    assert positions == [1841] if label == "canary" else len(positions) == 7
    preflights[label] = {"path": output_path, "sha256": sha(output_raw), "positions": positions,
                         "same_complete_payload_except_operator_selection": True}
print(json.dumps({
    "scope": "actual M5 a385 native witness compared with M1 and preserved historical M5 captures",
    "new_witness": {"path": NEW_PATH, "sha256": NEW_SHA, "operator_revision": selected["operator_revision"]},
    "m1_reference": {"revision": M1_REVISION, "path": M1_PATH, "sha256": sha(m1_raw)},
    "source_files_compared": 50,
    "publication_files_compared": 53,
    "complete_program_maps_equal_m1": True,
    "runtime_equal_both_historical_m5_witnesses": True,
    "historical_witnesses_unchanged": historical_pins,
    "publication_changes_from_e160": changes,
    "runtime": selected["runtime"],
    "real_m5_preflights": preflights,
    "source_binding": False,
    "scientific_review": False,
}, sort_keys=True, indent=2))
