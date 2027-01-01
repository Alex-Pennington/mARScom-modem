# SPDX-License-Identifier: GPL-3.0-or-later
"""Retained inputs only. Reuse the CW08 observer without changing its gate."""
import json
from pathlib import Path
import sys

import cw08 as c

SEED = 26128004
WAVES = {
    'dual': 'b9e848740a2c78106a4af597ca88b78de8b65f4ec4025436ced317f3289255a6',
    'early': '1ac62b4e5fc293c9ab72d29fac08ee54203ee125cb8796c9a7f72ffba5f31b35',
    'late': 'c0163d48d9222f43c5e1e7b3f2321720b4890c51e924ef05a8842c6511ffecd9',
    'full': '53eb6377bdc958541a06f42e22ba88e2c0ce61fcfd2bb54543773629204d37e0',
}


def score(out, old, verify):
    c.check(not out.is_relative_to(c.ROOT), 'external build')
    key = c.pin(out, c.FILES)
    c.check(key == (out/'pin').read_text(), 'changed observer')
    for m, sha in WAVES.items():
        c.check(c.digest(old/f'{SEED}-{m}'/'wave') == sha, 'prior waveform')
    original = c.OLD, c.WAVES
    try:
        c.OLD, c.WAVES = SEED, WAVES
        c.group_run(old, out, key+' '+c.digest(Path(__file__)), 0, set(), verify)
    finally:
        c.OLD, c.WAVES = original
    result = {}
    for m in WAVES:
        rows = json.loads((out/f'{SEED}-{m}'/'row.json').read_text())[-1]
        result[m] = c.audit(SEED, m, rows)[1]
    print(result)
    return result == dict(dual='EE', early='EE', late='WE', full='WE')


if __name__ == '__main__':
    c.check(sys.argv[3:] in ([], ['--verify']), 'arguments')
    if not score(Path(sys.argv[1]).resolve(), Path(sys.argv[2]), bool(sys.argv[3:])):
        sys.exit(3)
