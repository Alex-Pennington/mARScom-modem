# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare every returned result with a local deterministic replay of the pinned input."""
import json
from pathlib import Path
import platform
import runpy
import sys

task, seed, arch, attempt, code = sys.argv[1:]
if code != '0' or arch not in ('aarch64','x86_64'):
    raise SystemExit('bad receipt')
worker = runpy.run_path(str(Path(__file__).with_name('worker.py')))
reference = worker['batch'](task, seed, platform.machine())
for record in reference:
    record['arch'] = arch
expected = (json.dumps(reference,sort_keys=True)+'\n').encode()
if (Path(attempt)/'result.json').read_bytes() != expected:
    raise SystemExit('result differs from pinned replay')
