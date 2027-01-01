# SPDX-License-Identifier: GPL-3.0-or-later
"""Second CW26 gate. Check a verified group for gains over CW25, without another decode."""
from pathlib import Path
import json
import sys
from cw01_stock import check
from cw02 import digest
import cw23
import cw25
import cw26


def incremental(path, group):
    count = 0
    for n, m in cw26.roster(group):
        folder = path/f'{n}-{m}'
        key, seed, mode, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((seed, mode, sha) == (n, m, digest(folder/'wave')), 'identity')
        base, word, arms, local = cw23.split(lines[:2]+lines[3:])
        x, trial = map(cw23.cw08.c.parse, lines[1:3])
        old = cw25.veto(x, word, arms, local)
        new = cw26.veto(x, word, arms, local)
        check(not old or new, 'dropped veto')
        check(trial == (x._replace(eom=0, end=-1, got=b'') if new else x), 'delivery')
        if new and not old:
            truth = bytes.fromhex(lines[0].split()[0])
            check(x.eom and x.got != truth and all(v[2].got == truth for v in arms), 'safety')
            count += 1
    return count


if __name__ == '__main__':
    gain = incremental(Path(sys.argv[1]), int(sys.argv[2]))
    print('additional wrongs withheld', gain)
    sys.exit(0 if gain else 3)
