#!/usr/bin/env bash
# Use the observer from 685 on both offline #100 builds.
set -euo pipefail
work=$(realpath "$1")
export PYTHONPATH="$PWD/tests/sindri/90"
cd "$work/third_party/m110-modem"
for name in modem_rx trial; do
    python3 -B - "$name" <<'PY'
from pathlib import Path
import sys
from repeats685 import EXTRA
anchor,trace = EXTRA[0]
src = Path('api',sys.argv[1]+'.cpp').read_text()
assert src.count(anchor)==1
trace = 'FILE *o852=std::fopen("terms852.txt","a"); if (!o852) std::abort();\n'+trace.replace('stderr','o852')+'std::fclose(o852);\n'
Path('api/terms852.cpp').write_text(src.replace(anchor,trace+anchor))
PY
    g++ -std=c++17 -O2 -ffp-contract=off -pthread -I. -Isrc -D_USE_MATH_DEFINES \
        api/terms852.cpp test/rx/observe.cpp -o "$work/${name}852"
done
