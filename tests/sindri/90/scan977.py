"""All optimal adjacent pairs at consecutive rolling horizons, including ties."""
from collections import Counter
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from joint976 import build, joint, verify
from metric916 import read
from prefix918 import EDGES
from quarter957 import BAD


def bit(a, b):
    return 1 << (2*a+b)


def horizons(v, length=1920):
    # Each nibble is a set of possible ordered pairs at one fixed position.
    # Equal-cost paths to a state have identical possible future costs.
    costs, masks = [0]+[10**9]*63, [0]*64
    local = [bit((s >> 4) & 1, s >> 5) for s in range(64)]
    limit = (1 << (35*4))-1
    for j in range(length+34):
        u, w = v[2*j:2*j+2]
        nxt, incoming = [10**9]*64, [0]*64
        for s, _, t, x, y in EDGES:
            if costs[s] == 10**9:
                continue
            value = costs[s]+2*(u*x+w*y)
            if value < nxt[t]:
                nxt[t], incoming[t] = value, masks[s]
            elif value == nxt[t]:
                incoming[t] |= masks[s]
        costs = nxt
        masks = [((m << 4) & limit) | p for m, p in zip(incoming, local)]
        if j >= 34:
            best = min(costs)
            opt = 0
            for c, m in zip(costs, masks):
                if c == best:
                    opt |= m
            if j >= 35:
                yield previous, (opt >> 136) & 15
            previous = (opt >> 132) & 15


def audit(v, i, pair):
    for costs, actual in zip(joint(v, i), pair, strict=True):
        assert actual == sum(bit(*k) for k,c in costs.items() if c == min(costs.values()))


def assess(truth, v, early):
    c = Counter()
    inspected = set()
    for i, p in enumerate(horizons(v)):
        a,b = p
        chosen = bit(*early[i:i+2])
        assert a & (12 if early[i] else 3) and b & (10 if early[i+1] else 5)
        wrong = chosen != bit(*truth[i:i+2])
        hits = bool(a & chosen) + bool(b & chosen)
        tie = any(t.bit_count() > 1 for t in p)
        c[wrong, hits, tie] += 1
        if i in (0, 681, 1918) or ((tie or hits == 0) and (tie,hits) not in inspected):
            audit(v,i,p)
            inspected.add((tie,hits))
    assert c.total() == 1919
    return c


def run(exe, folder):
    audit([0]*4680, 0, next(horizons([0]*4680)))
    total = Counter()
    for seed, expected in BAD.items():
        for index, errors in enumerate(expected):
            truth, v = read(folder, f'{seed}-{index}')
            (early,_), = verify(exe, truth, [v], False)
            assert sorted(i for i,(x,y) in enumerate(zip(early,truth)) if x != y) == errors
            c = assess(truth, v, early)
            total.update(c)
            print(seed, index, 'wrong bits', len(errors), 'wrong both unique', c[True,2,False],
                  'correct excluded', sum(n for (bad,h,_),n in c.items() if not bad and h<2),
                  'neither',sum(n for (_,h,_),n in c.items() if not h), flush=True)
    print(sorted(total.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), Path(sys.argv[2]))
