#!/bin/bash
# From the source root, OUT must be an empty absolute directory.
set -euo pipefail
: "${OUT:?set OUT to an absolute output directory}"
src="$PWD/experiments/hf-phase4"
cd third_party/m110-modem
flags=(-std=c++17 -O2 -DM110A_SERIAL_REPLAY -I. -Isrc -ffp-contract=off -fno-fast-math -pthread -static
       "-ffile-prefix-map=$PWD=modem" "-ffile-prefix-map=$src=experiment" -Wl,--build-id=none)
g++ "${flags[@]}" "$src/test_feedback.cpp" -o "$OUT/test_feedback"
"$OUT/test_feedback"
g++ "${flags[@]}" api/modem_rx.cpp api/modem_tx.cpp "$src/trial.cpp" -o "$OUT/trial"
cd "$OUT"
mkdir smoke
./trial 2400L clean 100 smoke
python3 -I "$src/verify.py" 2400L clean 100 smoke 0
python3 -B "$src/check_smoke.py" smoke
cp "$src/verify.py" .
python3 -I - <<'PY'
from zipfile import ZipFile, ZipInfo
from pathlib import Path
import hashlib
with ZipFile('hf-phase4.zip','x') as z:
    for name in ('trial','verify.py'):
        entry=ZipInfo(name)
        entry.external_attr = (0o100755 if name=='trial' else 0o100644)<<16
        z.writestr(entry,Path(name).read_bytes())
for name in ('trial','hf-phase4.zip'):
    print('::notice title=Phase4 digest::',name,hashlib.sha256(Path(name).read_bytes()).hexdigest())
PY
