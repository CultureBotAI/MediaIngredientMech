#!/usr/bin/env bash
# Purpose: identical M5 plan/canary/cohort launcher for the 131-key material inventory.
# Inputs: frozen source files plus small pinned code/selection; outputs: aggregate receipts.
# Scope: material inventory evidence only, MIM draft review, 2026-12-09.
set -euo pipefail
mode=${1:?Supply plan, canary or cohort}
case "$mode" in plan|canary|cohort) ;; *) exit 2 ;; esac
task_dir=/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay/.local/records/bacdive-typed-inventory-131-20261209
source_root=/Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/kg-microbe-mim-1788-20261107
runtime="$source_root/.venv/bin/python"
args=("$mode" --selection "$task_dir/inputs/selection.json"
      --catalogue "$source_root/data/raw/assay_kits_simple.json"
      --raw "$source_root/data/raw/bacdive_strains.json"
      --kg "$task_dir/kg" --output "$task_dir/reports/$mode.json")
if [[ "$mode" == cohort ]]; then
    args+=(--canary "$task_dir/reports/canary.json")
fi
export PYTHONDONTWRITEBYTECODE=1
exec "$runtime" "$task_dir/scripts/adhoc/inventory_bacdive_typed_materials_131.py" "${args[@]}"
