# SPDX-License-Identifier: GPL-3.0-or-later
"""Check three modal words under every single start-state omission. No changes."""
from collections import Counter
from tempfile import TemporaryDirectory
from pathlib import Path

import access604ib as ib
import marker604hz as hz
import stages604hy as hy
import views604hw as hw


def unique(values):
    top = Counter(values).most_common(2)
    if not top or (len(top) == 2 and top[0][1] == top[1][1]):
        return None
    return top[0][0]


def stability(rows):
    # The transmitted first six bits are the last six trellis inputs.
    if (len(rows) != 1536 or len({r[1] for r in rows}) != 1536 or
            any(n != j+1 or v >> 34 != j//24 for j, (n, v, _, _) in enumerate(rows))):
        raise ValueError('path order or initial state')
    def modes(omit):
        pairs = [(a, b) for _, v, a, b in rows if (v >> 34) != omit]
        return (unique(a for a, b in pairs), unique(b for a, b in pairs),
                unique(a for a, b in pairs if a == b))

    full = modes(None)
    different = sum(modes(s) != full for s in range(64))
    pick = full[0] if not different and len(set(full)) == 1 else None
    return full, different, pick


def observe(seed, i, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    block = (ref+hz.EOM)[5*i:5*i+5]
    if len(block) != 5:
        raise ValueError('partial target')
    truth = int.from_bytes(block, 'big')
    rows = [(int(n), int(v, 16), int(a, 16), int(b, 16))
            for _, j, n, v, a, b in (s.split() for s in trace.splitlines()
                                     if s.startswith('View ')) if int(j) == i]
    full, different, pick = stability(rows)
    state, data, _, _ = hy.parse(out)[0]
    stock = (data + (hz.EOM if state[2] else b''))[5*i:5*i+5]
    if len(stock) != 5:
        raise ValueError('unreleased target')
    def error(x):
        return None if x is None else (x ^ truth).bit_count()
    result = (error(int.from_bytes(stock, 'big')), tuple(map(error, full)),
              different, error(pick))
    same = None if pick is None else pick == int.from_bytes(stock, 'big')
    print(seed, i, result, same)
    return result, same


def roster():
    for args in ib.inputs():
        yield 'delay', args, list(ib.EXPECTED[int(args[0])])
    for (key, level), args in hy.inputs(hy.CASES+hz.CASES):
        if (key, level) in [(7, -3), (33, -5), (37, -5), (13, 8)]:
            yield 'ordinary', args, [{7: 0, 33: 6, 37: 4, 13: 2}[key]]
    for case, i, _, _ in hw.PROBES:
        seed, *args, order = case
        yield 'historical', list(map(str, [seed, 'short', *args, 'both', order])), [i]


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        ib.build(d/'shadow')
        hy.build(d/'views')
        for source, args, indices in roster():
            exe = d/'shadow' if source == 'delay' else d/'views'
            out, trace, _ = hy.paired(exe, args, d/'wave')
            for i in indices:
                observe(int(args[0]), i, out, trace)
