from zipfile import ZipFile, ZipInfo
from pathlib import Path
with ZipFile('../worker.zip', 'w') as z:
    for name in ('trial.py', 'verify.py', 'expected.json'):
        z.writestr(ZipInfo(name), Path(name).read_bytes())
