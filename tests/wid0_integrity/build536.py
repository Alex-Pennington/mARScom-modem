# SPDX-License-Identifier: GPL-3.0-or-later
"""Rebuild the private 536 probes from the pinned modem/ tree in fresh scratch."""
from pathlib import Path
from unittest.mock import patch
from hashlib import sha256
import subprocess
import prepare530, probe530, marker530, stop531, joint532, lag531, suffix532, delay531

if not Path('trace529').exists():
    prepare530.prepare(Path('modem'))
with patch.object(subprocess,'run',prepare530.defer_compile):
    for module in (probe530,marker530,stop531,lag531,joint532,suffix532,delay531):
        dest = joint532.parser if module is joint532 else module.dest
        if not dest.exists():
            module.build()
for name in ('rescue528','probe530','suffix532','oracle532','delay531'):
    f = Path(name)/'probe'
    if not f.exists():
        prepare530.compile_probe(f.parent)
    print(name,sha256(f.read_bytes()).hexdigest(),flush=True)
