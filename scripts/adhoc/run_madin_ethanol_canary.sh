#!/usr/bin/env bash
# One original-parent Madin writer canary, exact private native tree; 2026-12-09.
# Inputs: prepared MIM checkout and existing KG Python runtime. Output: private
# raw writer files plus material-only receipt. No source or M5 writes.
set -euo pipefail
canary_repo=$(cd "$(dirname "$0")/../.." && pwd)
canary_native="$canary_repo/.temp/madin-material-canary/native-code"
: "${MADIN_CANARY_PYTHON:?Set the existing KG Python interpreter explicitly}"
export PYTHONPATH="$canary_native:$canary_repo/scripts/adhoc"
export KG_MICROBE_METPO_TEMPLATE_DIR="$canary_native/data/raw"
cd "$canary_native"
exec "$MADIN_CANARY_PYTHON" "$canary_repo/scripts/adhoc/run_madin_ethanol_canary.py"
