# SPDX-License-Identifier: GPL-3.0-or-later
"""Package one byte-identical Python-only kit for the two worker classes."""
import hashlib
import json
from pathlib import Path
import zipfile
from generate import jobs, cells

source = Path(__file__).resolve().parent
target = Path('wid0.zip')
with zipfile.ZipFile(target.with_suffix('.tmp'), 'w') as z:
    for script in ('worker.py','verify.py'):
        z.writestr(zipfile.ZipInfo(script), (source/script).read_bytes())
    for name,seed,mode,i in jobs():
        path = Path('inputs')/(name+'.json')
        raw = path.read_bytes()
        r = json.loads(raw)
        if (name,seed,mode,*cells[i]) != tuple(r[k] for k in ('task','seed','mode','hz','ppm','snr')):
            raise ValueError(name)
        z.writestr(zipfile.ZipInfo(path.as_posix()),raw)
target.with_suffix('.tmp').replace(target)
print(hashlib.sha256(target.read_bytes()).hexdigest(),target)
