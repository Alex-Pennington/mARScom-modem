# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66. Score only the verified transfer prefix, with no decoding or substitution."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw59 import cw05, flag, split
from cw60_audit import blind
from cw61_audit import MODES
from cw62_audio import tables
from cw63_score import summarize
from cw64_audit import native, marker
from cw65 import vote
from cw66 import compare, grade
from cw66_recount import outcome


def confirm(row):
    lines, logs = row
    _, _, _, (ends, arms, stages) = split([lines[:-1], logs], int(lines[0].split()[1]))
    views = [v for _, _, v in arms]
    x = cw05.parse(lines[2])
    hit = flag(x, ends, views, stages)
    check(hit == blind(lines[:-1]), 'independent flag')
    return hit, ends, tuple(v.got for v in views)


def audit(root, binary):
    order = [(26144304+i, m) for m in MODES for i in (0, 1)][:19]
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in order}, 'stopping pair')
    basis, pulse = tables(binary)
    summary, choices = Counter(), Counter()
    seen, pins = set(), set()
    for n, m in order:
        p = root/f'{n}-{m}'
        tag, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        wave = (p/'wave').read_bytes()
        pins.add(tag)
        check((seed, mode, arm) == (n, m, (n+MODES.index(m)) % 2)
              and len(pins) == 1 and h == sha256(wave).hexdigest() and h not in seen, 'receipt')
        seen.add(h)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(msg.hex() == rows[1][0][1].split()[0], 'truth')
        state = outcome(rows, msg, m)
        hit, ends, views = confirm(rows[0])
        check((hit, ends, views) == confirm(rows[1]), 'paired flag')
        stop = m == 'combined'
        check(hit == stop, 'wrong flag scope')
        if m not in ('dual', 'dip', 'third', 'combined'):
            check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
            continue
        x = np.frombuffer(wave, np.float64)
        result, payload, counts, pairs = compare(rows[0], x, basis, pulse)
        check(state == ('WWWW' if stop else 'EEEE'), 'stress outcome')
        a = rows[0][0]
        check(all(bytes.fromhex(s.split()[17]) == payload
                  for lines, _ in rows for s in lines[2:4]), 'different payload')
        if stop:
            check(views == (msg, msg) and len(msg) == len(payload) == 15
                  and payload[:5]+payload[10:] == msg[:5]+msg[10:]
                  and sum((a^b).bit_count() for a, b in zip(payload, msg)) == 4,
                  'isolated error')
            for lines, _ in rows:
                w = native(lines)
                check(marker(w) == 120 and len(w) == 4 and
                      b''.join(v.to_bytes(5, 'big') for v in w) ==
                      payload+bytes.fromhex('4b65a5b200'), 'native end')
            print('end evidence', ends, 'local exact', len(views))
        ref = None
        if m in ('third', 'combined'):
            ref = (np.fromfile(root/f'{n}-nullcw'/'wave', np.float64) -
                   np.fromfile(root/f'{n}-null'/'wave', np.float64))
        counts.update(summarize(result, p.name, msg, ref))
        counts.update(grade(payload, pairs, msg))
        summary.update(counts)
        for source, w, raw, adjusted in pairs:
            correct = w == int.from_bytes(msg[5:10], 'big')
            choices[source, correct, vote(raw), vote(adjusted)] += 1
            print(n, m, source, correct, raw, adjusted)
    print(dict(summary))
    print(dict(choices))
    return 0 if (summary['opportunities'] == summary['adjusted_alternative'] == 1
                 and not summary['adjusted_false'] and not summary['spurious']
                 and summary['accurate'] == 6 and summary['bypass_folds'] == 8) else 3


if __name__ == '__main__':
    sys.exit(audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
