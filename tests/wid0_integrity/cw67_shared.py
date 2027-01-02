# SPDX-License-Identifier: GPL-3.0-or-later
"""CW67. Counterfactual shared decisions on verified audio. No receiver execution."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw45_audit import MARKER
from cw61_audit import MODES
from cw62_audio import tables
from cw64_audit import marker
from cw65 import vote
from cw65_audit import windows
from cw65_stages import contrast
from cw66_recount import outcome
from cw67 import proposal


def neighbors(data):
    """Return all second-word single-bit neighbors. No label enters construction."""
    check(len(data) in (14, 15), 'length')
    word = int.from_bytes(data[5:10], 'big')
    return [data[:5]+(word ^ (1 << i)).to_bytes(5, 'big')+data[10:] for i in range(40)]


def construct(row, new):
    """Change only the two local payload copies and their second-word pass values."""
    original, logs = row
    changed = original.copy()
    idx, = [j for j, line in enumerate(original) if line.startswith('observer ')]
    frame = (new+MARKER).ljust(20, bytes(1))
    packed = [int.from_bytes(frame[k:k+5], 'big') for k in range(0, 20, 5)]
    check(marker(packed) == 8*len(new), 'earlier marker')
    for arm in (1, 2):
        fields = original[idx+arm].split()
        before = bytes.fromhex(fields[17])
        check(new[:5]+new[10:] == before[:5]+before[10:] and
              sum((a ^ b).bit_count() for a, b in zip(before, new)) == 1, 'change scope')
        fields[17] = new.hex()
        changed[idx+arm] = ' '.join(fields)
        indices = [k for k in range(idx+3, len(original)) if original[k].startswith(f'{arm} ')]
        check(len(indices) == 4, 'passes')
        k = indices[1]
        changed[k] = ' '.join(original[k].split()[:4]+[str(packed[1])]*3)
    return [changed, logs]


def counts(wave, start, reference, choices, basis, pulse):
    words = [int.from_bytes(v[5:10], 'big') for v in choices]
    check(len(set(words)) == 40, 'neighbor set')
    (raw, adjusted), _ = contrast(wave, start, reference, words, basis, pulse)
    t = Counter()
    for key, values in (('raw', raw), ('adjusted', adjusted)):
        for d in values:
            t[key, vote(d)] += 1
    return t


def audit(root, binary):
    order = [(26144704+i, m, (j+i) % 2) for j, m in enumerate(MODES)
             for i in ((1,) if m == 'combined' else (0, 1))]
    check({f.name for f in root.iterdir()} == {f'{n}-{m}' for n, m, _ in order}, 'prefix')
    basis, pulse = tables(binary)
    pins, seen = set(), set()
    groups = {k: Counter() for k in ('control', 'wrong', 'exact local')}
    for n, m, first in order:
        p = root/f'{n}-{m}'
        pin, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        wave = (p/'wave').read_bytes()
        pins.add(pin)
        check((n, m, first) == (seed, mode, arm) and h == sha256(wave).hexdigest()
              and h not in seen and len(pins) == 1, 'receipt')
        seen.add(h)
        if m not in ('dual', 'dip', 'third', 'combined'):
            continue
        (a, _), (b, _) = rows
        check(windows(a) == windows(b), 'paired windows')
        if windows(a)['matched'] != 2:
            continue
        msg = bytes.fromhex(a[1].split()[0])
        state = outcome(rows, msg, m)
        check(state == ('WWWW' if m == 'combined' else 'EEEE'), 'original outcome')
        x, other = proposal(rows[1])
        pos, = [j for j, s in enumerate(b) if s.startswith('observer ')]
        local, twin = (bytes.fromhex(s.split()[17]) for s in b[pos+1:pos+3])
        check(local == twin == msg and (other or x.got) == local, 'original views')
        alternatives = neighbors(local)
        for new in alternatives:
            for row in rows:
                original, proposed = proposal(construct(row, new))
                check(original.got == x.got and proposed == new, 'constructed flag')
        y = np.frombuffer(wave, np.float64)
        group = 'wrong' if other else 'control'
        t = counts(y, round(x.data), x.got, alternatives, basis, pulse)
        print(n, m, group, dict(t))
        groups[group].update(t)
        if other:
            groups['exact local'].update(counts(y, round(x.data), local, alternatives, basis, pulse))
    for name, t in groups.items():
        check(sum(t.values()) == (160 if name == 'control' else 80), 'comparison coverage')
        print(name, dict(t))
    return 3 if any(v['adjusted', 1] for v in groups.values()) else 0


if __name__ == '__main__':
    check(len(sys.argv) == 3, 'usage')
    sys.exit(audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
