#!/usr/bin/env bash
# Purpose: bounded M5 operator transfer and actual native capture for MIM #1914.
# Inputs: the proven private M1 transfer directory (bundle and sparse paths).
# Outputs: one new M5 sparse operator, physical capture, and an M1 raw copy.
# 2026-12-09. No dependency installation, deletion, process signal or witness rewrite.
set -euo pipefail

transfer_dir=${1:?Pass the private M1 qualified-a385-transfer directory}
bundle="$transfer_dir/a385e9ed7-from-e16099f31.bundle"
test "$(shasum -a 256 "$bundle" | cut -d ' ' -f 1)" = c5df598af86afc01a52d087d692d96df94e8d704a8cbd8b53996385c3e711ff6
test ! -e "$transfer_dir/m5-operator.json"

ssh -o BatchMode=yes -o ConnectTimeout=10 marcins-MacBook-Pro-3.local /bin/bash -s <<'REMOTE'
set -euo pipefail
parent=/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf
target="$parent/qualified-operator-a385e9ed7"
ancestor="$parent/qualified-ancestor-e16099f31"
test ! -e "$target"
test ! -L "$target"
available=$(df -Pk "$parent" | awk 'NR == 2 {print $4}')
test "$available" -ge 262144
test "$(git --no-optional-locks -C "$ancestor" rev-parse HEAD)" = e16099f31eeea8d902698e677a66a8ace5deb7ff
git init --initial-branch=transfer/a385-bootstrap "$target"
printf '%s\n' /Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.git/objects > "$target/.git/objects/info/alternates"
git -C "$target" remote add origin https://github.com/CultureBotAI/MediaIngredientMech.git
mkdir -p "$target/.temp/transfer"
git --no-optional-locks -C "$target" cat-file -t e16099f31eeea8d902698e677a66a8ace5deb7ff
REMOTE

scp -q "$bundle" "$transfer_dir/sparse-paths.txt" marcins-MacBook-Pro-3.local:/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/transfer/

ssh -o BatchMode=yes -o ConnectTimeout=10 marcins-MacBook-Pro-3.local /bin/bash -s <<'REMOTE'
set -euo pipefail
parent=/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf
target="$parent/qualified-operator-a385e9ed7"
bundle="$target/.temp/transfer/a385e9ed7-from-e16099f31.bundle"
python=/Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/bin/python
test "$(shasum -a 256 "$bundle" | cut -d ' ' -f 1)" = c5df598af86afc01a52d087d692d96df94e8d704a8cbd8b53996385c3e711ff6
git -C "$target" bundle verify "$bundle"
git -C "$target" -c gc.auto=0 fetch --no-tags "$bundle" HEAD:refs/heads/operator/qualified-a385
git -C "$target" sparse-checkout init --no-cone
git -C "$target" sparse-checkout set --no-cone --stdin < "$target/.temp/transfer/sparse-paths.txt"
git -C "$target" sparse-checkout add --skip-checks /.gitignore
git -C "$target" checkout operator/qualified-a385
test "$(git --no-optional-locks -C "$target" rev-parse HEAD)" = a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2
test "$(git --no-optional-locks -C "$target" rev-parse 'HEAD^{tree}')" = f9f3b3d27a2603910319f48d608d72ff26d47283
test ! -e "$target/.temp/transfer/m5-operator.json"
date -u '+%Y-%m-%dT%H:%M:%SZ' > "$target/.temp/transfer/capture-started.txt"
(cd "$target" && PYTHONPATH="$target/src" GIT_NO_LAZY_FETCH=1 "$python" scripts/adhoc/check_qualified_successor_operator_1871.py inspect) > "$target/.temp/transfer/m5-operator.json" 2> "$target/.temp/transfer/native-capture.stderr"
test -s "$target/.temp/transfer/m5-operator.json"
test -z "$(git --no-optional-locks -C "$target" status --porcelain)"
test "$(git --no-optional-locks -C "$parent/qualified-ancestor-e16099f31" rev-parse HEAD)" = e16099f31eeea8d902698e677a66a8ace5deb7ff
shasum -a 256 "$target/.temp/transfer/m5-operator.json"
du -sk "$target"
df -k "$target"
REMOTE

scp -q marcins-MacBook-Pro-3.local:/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7/.temp/transfer/m5-operator.json "$transfer_dir/m5-operator.json"
shasum -a 256 "$transfer_dir/m5-operator.json"
