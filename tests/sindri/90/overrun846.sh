#!/usr/bin/env bash
# Two local diagnostics only, no queue interaction.
set -euo pipefail
cluster=$(realpath "$1")
work=$(realpath "$2")
src=95a312500f998a3707038d117b9d1fb63d790f57:workloads/marscom-modem/sindri-300s-terminal-arm64
mkdir "$work"
mkdir "$work/src"
git archive 7277795f3b98a300d80f2be224141048cc38aed0 third_party/m110-modem | tar -C "$work/src" -xf -
for file in core.py verify.py task.py observe.py; do
    git -C "$cluster" show "$src/$file" > "$work/$file"
done
git -C "$cluster" show "$src/build.sh" | sed -n '/^root=\$PWD$/,/^cd "\$work"$/p' > "$work/compile"
cd "$work/src"
work="$work" bash -eu "$work/compile"
cd "$work"
for i in 0 13; do
    mkdir -p "fresh/$i" "work$i"
    args=(--task-id "fresh/$i" --seed "$((7970101+i))" --attempt-dir "$work/fresh/$i")
    python3 -I task.py "${args[@]}" --work-dir "$work/work$i"
    python3 -I verify.py "${args[@]}" --exit 0
done
