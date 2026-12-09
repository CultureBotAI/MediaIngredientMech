#!/usr/bin/env bash
# Purpose: run the real row1841 canary, then seven CAS checks for MIM #1914.
# Inputs: current three selectors, existing M5 originals, and actual a385 witness.
# Outputs: immutable private M5/M1 diagnostic receipts. 2026-12-09.
# No bind invocation, dependency installation, cache deletion or process control.
set -euo pipefail
mode=${1:?Choose canary or full}
transfer_dir=${2:?Pass the private M1 qualified-a385-transfer directory}
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
case "$mode" in canary|full) ;; *) exit 2 ;; esac
test ! -e "$transfer_dir/composed-m5-$mode.json"

if [ "$mode" = canary ]; then
    test ! -e "$transfer_dir/m5-cas-helper.sha256"
    (cd "$script_dir" && shasum -a 256 prepare_qualified_seven_cas.py prepare_seven_current_cas_diagnostics.py prepare_five_held_cas_diagnostics.py) > "$transfer_dir/m5-cas-helper.sha256"
    ssh -o BatchMode=yes -o ConnectTimeout=10 marcins-MacBook-Pro-3.local 'mkdir /Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/cas-a385'
    scp -q "$script_dir/prepare_qualified_seven_cas.py" "$script_dir/prepare_seven_current_cas_diagnostics.py" "$script_dir/prepare_five_held_cas_diagnostics.py" marcins-MacBook-Pro-3.local:/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/cas-a385/
    ssh -o BatchMode=yes -o ConnectTimeout=10 marcins-MacBook-Pro-3.local 'cd /Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/cas-a385 && shasum -a 256 prepare_qualified_seven_cas.py prepare_seven_current_cas_diagnostics.py prepare_five_held_cas_diagnostics.py' > "$transfer_dir/m5-cas-helper-readback.sha256"
    cmp "$transfer_dir/m5-cas-helper.sha256" "$transfer_dir/m5-cas-helper-readback.sha256"
fi

ssh -o BatchMode=yes -o ConnectTimeout=10 marcins-MacBook-Pro-3.local /bin/bash -s -- "$mode" <<'REMOTE'
set -euo pipefail
parent=/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf
operator="$parent/qualified-operator-a385e9ed7"
run_dir="$operator/.temp/cas-a385"
mim_python=/Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/bin/python
case "$1" in
    canary) arguments=(preflight --position 1841); output="$run_dir/composed-m5-canary.json" ;;
    full) test -s "$run_dir/composed-m5-canary.json"; arguments=(preflight); output="$run_dir/composed-m5-full.json" ;;
    *) exit 2 ;;
esac
test ! -e "$output"
test "$(git --no-optional-locks -C /Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/culturebotai-claw rev-parse HEAD)" = 5669421db46a6e6142479caecd761dc57928ac78
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$operator/src" "$mim_python" "$run_dir/prepare_qualified_seven_cas.py" \
  --operator "$operator" --operator-witness "$operator/.temp/transfer/m5-operator.json" \
  --acquisition "$parent/five-held-cas-native" \
  --claw /Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/culturebotai-claw \
  --historical /Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.temp/all-unmatched-20261107/integration/stable-full-combined-source-target-20261117-v1/.temp/current-source-diagnostics-7bcc5a5b-20261126-v1/CLAIMS.json \
  "${arguments[@]}" > "$output" 2> "$output.stderr"
test -s "$output"
shasum -a 256 "$output"
REMOTE

scp -q "marcins-MacBook-Pro-3.local:/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/cas-a385/composed-m5-$mode.json" "$transfer_dir/composed-m5-$mode.json"
shasum -a 256 "$transfer_dir/composed-m5-$mode.json"
