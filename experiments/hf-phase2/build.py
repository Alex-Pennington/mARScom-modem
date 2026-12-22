"""Build the architecture-independent ZIP and verify one case natively."""
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZipInfo


with tempfile.TemporaryDirectory() as out:
    common = ['d1/f5/s4/r0', '202612325040', out]
    subprocess.run([sys.executable, '-I', 'trial.py', *common], check=True)
    subprocess.run([sys.executable, '-I', 'verify.py', *common, '0'], check=True)
with ZipFile(sys.argv[1], 'x') as z:
    for name in ['expected.json', 'trial.py', 'verify.py']:
        z.writestr(ZipInfo(name), Path(name).read_bytes())

