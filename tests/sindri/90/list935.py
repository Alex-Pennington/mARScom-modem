"""Bounded k-best prefix coverage with every eighth-place tie retained."""
from pathlib import Path
import sys

from agree922 import load
from metric916 import encode
from prefix918 import EDGES
from support929 import observe


def keep(rows, k):
    rows.sort()
    end = k
    while end < len(rows) and rows[end][0] == rows[k-1][0]:
        end += 1
    return rows[:end]


def prefixes(v, length=1920, k=8):
    # A strictly cheaper history in the same state admits every same suffix.
    paths = [[(0, 0)]] + [[] for _ in range(63)]
    for j in range(length):
        u, w = v[2*j:2*j+2]
        nxt = [[] for _ in range(64)]
        for s, b, t, x, y in EDGES:
            inc = 2*(u*x + w*y)
            flag = b << j
            nxt[t].extend((score + inc, word | flag) for score, word in paths[s])
        paths = [keep(row, k) for row in nxt]
    return keep([p for row in paths for p in row], k)


def captures(fresh, long, short, pairs):
    for label, folder, stem in [('9240101', fresh, '9240101-'), ('9240102', fresh, '9240102-'),
                                ('8080114-long', long, ''), ('8080114-short', short, ''),
                                ('9340101', pairs, '9340101-'), ('9340102', pairs, '9340102-')]:
        for kind in ('noise', 'intact'):
            yield label, kind, load(folder/(stem+kind))


def check(truth, v):
    rows = prefixes(v)
    _, final, _ = observe(v, 1920)

    def metric(bits):
        return sum(2*a*b for a, b in zip(encode(bits), v[:3840], strict=True))

    assert len(rows) >= 8 and len({w for _, w in rows}) == len(rows)
    for d, word in rows:
        assert d == metric([(word >> i) & 1 for i in range(1920)])
    assert rows[0][0] == metric(final)
    ref = metric(truth)
    lo = 1 + sum(d < ref for d, _ in rows)
    hi = sum(d <= ref for d, _ in rows)
    target = sum(b << i for i, b in enumerate(truth))
    present = any(w == target for _, w in rows)
    assert present == (ref <= rows[-1][0])
    return (lo, hi if present else None, len(rows), rows[0][0]-ref, rows[7][0]-ref)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for label, kind, (truth, v) in captures(*map(Path, sys.argv[1:])):
        print(label, kind, check(truth, v), flush=True)
