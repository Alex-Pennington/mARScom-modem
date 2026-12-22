# SPDX-License-Identifier: GPL-3.0-or-later
"""Local functional checks on smoke and the first full group. No pool dispatch."""
from pathlib import Path
import platform
import subprocess
import tempfile
import sys

root = Path(__file__).resolve().parent
arch = platform.machine()
with tempfile.TemporaryDirectory() as d:
    for task,seed in [('smoke','4540999'), ('seed-4540001','4540001')]:
        args = [task,seed,arch,d]
        run = [sys.executable,'-I',str(root/'worker.py'),*args]
        check = [sys.executable,'-I',str(root/'verify.py'),*args,'0']
        subprocess.run(run,check=True)
        subprocess.run(check,check=True)
        (Path(d)/'result.json').write_text('[]\n')
        if not subprocess.run(check,capture_output=True).returncode:
            raise RuntimeError('accepted bad evidence')
        args[2] = 'aarch64' if arch=='x86_64' else 'x86_64'
        if not subprocess.run(run[:3]+args,capture_output=True).returncode:
            raise RuntimeError('accepted wrong target')
print('positive and negative checks passed')
