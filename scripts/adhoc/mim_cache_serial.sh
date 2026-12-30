#!/bin/bash
# MIM #1940/#1999, 2026-12-29. Serial M1 pilot or gate from retained originals.
# Inputs: MIM_BENCH, MIM_CACHE_RUN, absolute interpreter, phase and unique label.
# Writes private measurements only. No network, writer, application or publication.
set -euo pipefail
set -C
umask 077
python_bin=$1
phase=$2
label=$3
[[ "$phase" == pilot || "$phase" == all ]]
[[ "$label" =~ ^[a-zA-Z0-9]+$ && "$python_bin" == /* ]]
cd "$(dirname "$0")/../.."
export PYTHONPATH="$PWD/src:$PWD" GIT_NO_REPLACE_OBJECTS=1 GIT_OPTIONAL_LOCKS=0
export GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=file PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
out=${MIM_CACHE_RUN:?}
test -s "${MIM_BENCH:?}/adoption.json"
check_space() {
    local volume
    for volume in . "$out"; do
        test "$(df -Pk "$volume" | tail -1 | tr -s ' ' | cut -d' ' -f4)" -ge 15728640
    done
}
check_space
exec >"$out/$label.$phase.log" 2>&1
trap 'rc=$?; date -u; echo "exit $rc"; echo "$rc" >"$out/$label.$phase.exit"' EXIT
date -u
df -h . "$out"
gate=scripts/adhoc/mim_replay_gate.py
pilot=scripts/adhoc/mim_compare_reviews.py
case $phase in
    pilot)
        for mode in cached original; do
            check_space
            "$python_bin" -B -s -u "$pilot" "$mode" pilot "${label}pilot$mode"
        done
        "$python_bin" -B -s -u "$gate" pilot "${label}pilotoriginal" "${label}pilotcached"
        ;;
    all)
        test "$(cat "$out/$label.pilot.exit")" = 0
        check_space
        "$python_bin" -B -s -u "$gate" run "${label}pilotoriginal" "${label}pilotcached" "$label"
        "$python_bin" -B -s -u "$gate" readback "${label}original" "${label}cached"
        ;;
    *) exit 2 ;;
esac
