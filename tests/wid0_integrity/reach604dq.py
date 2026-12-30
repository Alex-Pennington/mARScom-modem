# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen proposal coverage on the seven 604dp calls. No decoder decision."""
from archive604de import (Path, sys, np, arguments, patch, fragment604ac, replay,
                          parse, lists, listing, rescore, union, query, pack, rank)
from oracle604do import CASES, roster


def prepare(log, j):
    trace = [s.split() for s in log if s.startswith('Trace 0 ')][j]
    assert trace[3] == '0'
    pos = trace[2]
    ranked, = [s.split() for s in log if s.startswith(f'Ranked 0 {pos} ')]
    start, winner, *native = map(int, ranked[3:])
    assert len(native) == 1537 and winner == int(trace[-1])
    q = {}
    rows = [s.split() for s in log if s.startswith(f'Align604 0 {pos} ')]
    assert len(rows) == 1537+8*820
    for _, _, _, word, *raw in rows:
        v = max(map(float.fromhex, raw))
        assert np.isfinite(v) and q.setdefault(int(word), v) == v
    assert sorted((int(s[3]) for s in rows[:1537]), key=lambda w: (q[w], w),
                  reverse=True) == native
    assert rank(q, q)[0] == winner and start in native
    c, u, first, _ = parse(log, 0, j)
    old, left = lists(c, u, first)
    right = listing(rescore(c, union(u), first))[0].tolist()
    assert start == old[0] and len(left) == len(right) == 1536
    return q, native, left, right, winner, c, u, first


def grade(ordered, target):
    distances = [(w ^ target).bit_count() for w in ordered]
    first = next((k for k, x in enumerate(distances, 1) if x <= 2), None)
    nearest, top = min(distances), min(distances[:8])
    return nearest, top, first, nearest == 0 or top <= 2


def audit(d, order, record):
    t, truth, arms = record
    seed, row = t[0], (t, order)
    base, log = replay(d, d/'archive604de', row)
    assert base[1] == truth and list(base[2][0]) == arms[0][:5]+arms[0][-1:]
    data = {(j, 0): prepare(log, j) for j in CASES[seed][0]}
    pending = {k: sorted((set(v[2]+v[3])-v[0].keys()) | {v[4]})
               for k, v in data.items()}
    query(d, base, row, data, pending)
    for (j, _), (q, native, left, right, winner, c, u, first) in data.items():
        groups = [native, rank(left, q), rank(right, q)]
        target = pack(truth, j)
        assert winner == pack(arms[0][-1], j)
        print(seed, j, *(grade(g, target) for g in groups), flush=True)
        print('truth ranks (source, fit)', [
            (g.index(target)+1, ordered.index(target)+1) if target in g else None
            for g, ordered in zip((native, left, right), groups, strict=True)])
        np.savez(d/f'dq-{seed}-{j}.npz', native=native, left=left, right=right,
                 ids=list(q), scores=list(q.values()), winner=winner, target=target,
                 corr=c, used=u, first=first)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    with patch.object(fragment604ac, 'args', arguments):
        for order, record in roster(root)[:4]:
            audit(d, order, record)
