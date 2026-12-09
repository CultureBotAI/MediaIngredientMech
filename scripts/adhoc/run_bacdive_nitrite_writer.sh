#!/usr/bin/env bash
# Complete-parent nitrite writer plan/canary/cohort; MIM #1946 / #1948, 2026-12-09.
# Inputs are existing frozen originals and pinned native code; outputs are aggregate receipts.
set -euo pipefail
mode=${1:?Supply plan, canary or cohort}
case "$mode" in plan|canary|cohort) ;; *) exit 2 ;; esac
task_root=/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay/.local/worktrees/mim-bacdive-nitrite-writer-20261209
runtime=/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay/.local/worktrees/kgm-december-reviewed-pair-20261205/.venv/bin/python
raw=/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay/.local/records/m5-kgm-all-source-vocabulary-20261207/common-producer-m1-2009/data/raw/bacdive_strains.json
routing=/Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/kg-microbe/data/raw/metpo-properties.tsv
args=("$mode" --evidence "$task_root/reports/bacdive_nitrite_writer/material-inputs.json"
      --raw "$raw" --routing "$routing" --kg "$task_root/.temp/nitrite-native/kg"
      --output "$task_root/reports/bacdive_nitrite_writer/$mode.json")
if [[ "$mode" == cohort ]]; then
    args+=(--canary "$task_root/reports/bacdive_nitrite_writer/canary.json")
fi
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$task_root"
exec "$runtime" "$task_root/scripts/adhoc/replay_bacdive_nitrite_writer.py" "${args[@]}"
