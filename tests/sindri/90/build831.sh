#!/usr/bin/env bash
# Local build only. No controller interaction and no changes to either checkout.
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
cluster=$(realpath "$1")
out=$(realpath "$2")
pin=8441166b4dd64f29d19ceba52734959649945981
job=c52ef8c53ef426c29b9af692cec376eaae7230ea:workloads/marscom-modem/sindri-150s-gain-arm64
mkdir "$out"
git -C "$repo" archive "$pin" third_party/m110-modem | tar -C "$out" -xf -
git -C "$cluster" show "$job/observe.py" > "$out/observe.py"
# Only use the local compiler section of the pinned job. No fetch or packaging.
git -C "$cluster" show "$job/build.sh" | sed -n '/^compile(){/,/^compile api\/trial.cpp/p' > "$out/compile"
test "$(grep -c '^compile ' "$out/compile")" = 3
cd "$out/third_party/m110-modem"
python3 -I "$out/observe.py"
work="$out" root="$out" bash -eu "$out/compile"
