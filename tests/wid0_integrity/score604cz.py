# SPDX-License-Identifier: GPL-3.0-or-later
"""Score novel proposals after native selection. Keep reference diagnostics separate."""
from bound604cq import (paths, layers, observer, build, np, Path, sys, replay,
                        cases, TemporaryDirectory, chdir)
from novel604cy import original, RANKS
from parent604cn import pack


def query(added, t):
    ask = set(added) | {t}
    for w in added:
        n = (w^t).bit_count()
        if 0 < n <= 10:
            ask.update(*layers(w, t, depth=(n+1)//2))
    return ask


def reachable(w, t, q):
    n = (w^t).bit_count()
    if not n:
        return True
    if n > 10:
        return False
    depth = (n+1)//2
    return paths(w, t, q, depth=depth)[1] == depth


def select(old, added, q):
    key = lambda w: (q[w], w)
    return max(old, key=key), max(old.union(added), key=key)


def prepare(d, extra, seed, j, a):
    with np.load(d/f'cn-{seed}-{a}-{j}.npz') as z:
        old = original(z)
        t, win = int(z['target']), int(z['winner'])
        q = dict(zip(z['ids'].tolist(), z['scores'].max(1).tolist(), strict=True))
        pool = z['pool'].tolist()
    with np.load(extra/f'{seed}--3-{j}-{a}.npz') as z:
        assert t == int(z['target'])
        added = z['added'].tolist()
    assert len(set(added)) == len(added) == 64 and old.isdisjoint(added)
    return old, added, t, win, pool, q, query(added, t) | {win}


def audit(d, extra, exe, seed, blocks):
    row = dict(cases())[f'low-{seed}']
    base, _ = replay(d, d/'baseline', row)
    probes = {(j, a): prepare(d, extra, seed, j, a) for j in blocks for a in (0, 1)}
    with TemporaryDirectory() as tmp, chdir(tmp):
        for (j, a), data in probes.items():
            Path(f'query-{a}-{j}').write_text(''.join(f'{w}\n' for w in sorted(data[-1])))
        obs, log = replay(d, exe, row)
    assert obs == base
    for (j, a), (old, added, t, win, pool, q, ask) in probes.items():
        assert t == pack(base[1], j) and win == pack(base[2][a][-1], j)
        pos = [s.split()[2] for s in log if s.startswith(f'Trace {a} ')][j]
        ranked, = [s.split() for s in log if s.startswith(f'Ranked {a} {pos} ')]
        assert pool == list(map(int, ranked[5:])) and win == int(ranked[4])
        rows = [s.split() for s in log if s.startswith(f'BoundCQ query-{a}-{j} ')]
        assert [int(r[2]) for r in rows] == sorted(ask)
        for _, _, w, score in rows:
            v = float.fromhex(score)
            assert np.isfinite(v) and q.setdefault(int(w), v) == v
        before, after = select(old, added, q)
        assert before == win
        order = sorted(added, key=lambda w: (q[w], w), reverse=True)
        routes = [(i+1, (w^t).bit_count()) for i, w in enumerate(order) if reachable(w, t, q)]
        print(seed, j, a, 'errors', (before^t).bit_count(), (after^t).bit_count(),
              'same', before == after, 'margin', round(q[order[0]]-q[win], 9),
              'queries', len(ask), 'routes', routes, flush=True)
        np.savez(extra/f'cz-{seed}-{j}-{a}.npz', ordered=order, ids=list(q),
                 scores=list(q.values()), target=t, winner=win)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d, extra = (Path(x).resolve() for x in sys.argv[1:3])
    exe = d/'score604cz'
    build(exe, observer)
    for seed in dict.fromkeys(s for s, j in RANKS):
        audit(d, extra, exe, seed, [j for s, j in RANKS if s == seed])
