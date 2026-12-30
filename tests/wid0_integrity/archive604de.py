# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired shadow veto at four fixed 604ar calls. No change to decoder output."""
from unittest.mock import patch

import fragment604ac
from alignment604cd import instrument, build
from challenge604dc import (novel, rescore, union, lists, listing, parse, pack, np,
                             Path, sys, replay, rank, query, improve, expand)
from labels604ao import instrument as training
from paired604dd import agree
from repair604ar import roster

CALLS = {4802051: 1, 4802654: 4, 4906577: 4, 4903793: 1}


def observe(f):
    instrument(f)
    training(f)


def arguments(row):
    t, order = row
    return list(map(str, [t[0], 'short', *t[1:9], 'both', order]))


def extract(log, j, a, w):
    trace = [s.split() for s in log if s.startswith(f'Trace {a} ')]
    pos = trace[j][2]
    assert int(trace[j][-1]) == w and trace[j][3] == '0'
    ranked = [s.split() for s in log if s.startswith(f'Ranked {a} {pos} ')]
    if not ranked:
        return None
    entry, = ranked
    assert int(entry[4]) == w
    rows = [s.split() for s in log if s.startswith(f'Align604 {a} {pos} ')]
    assert len(rows) == 1537+820*8
    q = {}
    for _, _, _, v, *raw in rows:
        score = max(map(float.fromhex, raw))
        assert np.isfinite(score) and q.setdefault(int(v), score) == score
    assert rank(q, q)[0] == w
    c, u, first, _ = parse(log, a, j)
    old, left = lists(c, u, first)
    assert old[0] == int(entry[3])
    right = listing(rescore(c, union(u), first))[0].tolist()
    added = novel(left, right, set(old) | set(q))
    assert len(added) <= 64
    return q, added, w, None


def eligible(arms, j):
    if arms[0][:4] != arms[1][:4] or arms[0][:3] != (1, 1, 1):
        return False
    if any(len(r[-1])*4 != r[3] or len(r[-1]) < 10*(j+1) for r in arms):
        return False
    return pack(arms[0][-1], j) == pack(arms[1][-1], j)


def audit(d, r, order):
    t, truth, records = r
    seed, row = t[0], (t, order)
    j = CALLS[seed]
    base, _ = replay(d, d/'baseline', row)
    obs, log = replay(d, d/'archive604de', row)
    assert obs == base and obs[1] == truth
    arms = obs[2]
    assert list(arms[0]) == records[0][:5]+records[0][-1:]
    if not eligible(arms, j):
        print(seed, j, 'abstain endpoint or incumbent', flush=True)
        return
    w = pack(arms[0][-1], j)
    data = {(j, a): extract(log, j, a, w) for a in (0, 1)}
    if any(v is None for v in data.values()):
        print(seed, j, 'abstain call', flush=True)
        return
    query(d, base, row, data, {k: added+[w] for k, (_, added, _, _) in data.items()})
    starts = {k: rank(added, q) for k, (q, added, _, _) in data.items()}
    best = {k: rank([w, *starts[k]], q)[0] for k, (q, _, _, _) in data.items()}
    front = {k: v[:32] for k, v in starts.items()}
    for _ in range(2):
        pending = {k: sorted((set(expand(front[k]))-q.keys()) | {w})
                   for k, (q, _, _, _) in data.items()}
        query(d, base, row, data, pending)
        for k, (q, _, _, _) in data.items():
            improved, _ = improve(front[k], q)
            front[k] = improved[:8]
            best[k] = rank([best[k], *improved], q)[0]
    choices = tuple(best[j, a] for a in (0, 1))
    kept = agree((w, w), choices)
    target = pack(truth, j)
    print(seed, j, 'original, native, flat, kept',
          [(v^target).bit_count() for v in (w, *choices, kept[0])],
          'changed', [v != w for v in choices], 'agree', choices[0] == choices[1], flush=True)
    for (j, a), (q, _, _, _) in data.items():
        np.savez(d/f'de-{seed}-{a}.npz', ids=list(q), scores=list(q.values()),
                 start=starts[j, a], target=target, winner=w, after=best[j, a])


def report(root, d):
    build(d/'archive604de', observe)
    selected = [(order, r) for order, level, label, count, r in roster(root) if level == -3]
    assert [r[0][0] for _, r in selected] == list(CALLS)
    with patch.object(fragment604ac, 'args', arguments):
        for order, r in selected:
            audit(d, r, order)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
