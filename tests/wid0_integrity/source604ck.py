# SPDX-License-Identifier: GPL-3.0-or-later
"""Check how much of the observed coverage needs local expansion."""
from alignment604cd import build, instrument, expand
from dynamic604cg import case, replay, pack
from runs604cj import np, Path, sys, cover, minimum_prefix, explained


def distinct(pool, k):
    selected = []
    for w in pool:
        if all((int(w)^int(v)).bit_count() > 2 for v in selected):
            selected.append(w)
            if len(selected) == k:
                break
    return selected


def triples(pool, truth, bits=40):
    """Return all perfect three-boundary choices and first supporting ranks."""
    from itertools import combinations
    wrong = ((np.asarray(pool)[:, None]^truth) >> np.arange(bits)) & 1
    c = np.cumsum(np.pad(np.tile(wrong, (1, 2)), ((0, 0), (1, 0))), axis=1)
    first = {}
    for a in range(bits):
        for n in range(1, bits):
            good = np.flatnonzero(c[:, a+n] == c[:, a])
            if len(good):
                first[a, n] = int(good[0])+1
    for a, b, z in combinations(range(bits), 3):
        arcs = [(a, b-a), (b, z-b), (z, bits-z+a)]
        if all(key in first for key in arcs):
            yield (a, b, z), tuple(first[key] for key in arcs)


def report(d):
    exe = d/'native604cg'
    if not exe.exists():
        build(exe, instrument)
    (_, t, arms), log = replay(d, exe, case(29126417))
    truth = pack(t, 0)
    for arm in (0, 1):
        p = next(s.split()[2] for s in log if s.startswith(f'Trace {arm} '))
        pool, = [list(map(int, s.split()[5:])) for s in log if s.startswith(f'Ranked {arm} {p} ')]
        rows = [s.split()[3:] for s in log if s.startswith(f'Align604 {arm} {p} ')]
        visits = [int(s[0]) for s in rows]
        assert len(pool) == len(set(pool)) == 1537 and visits[1537:] == list(expand(pool[:8]))
        with np.load(d/f'predict604ci-{arm}.npz') as a:
            ids, ref = a['ids'], int(a['truth'])
            assert ref == truth
            q = explained(a['stats'][:-1]).sum(1)/a['energy'].sum(0)
        np.testing.assert_array_equal(np.unique(visits), ids)
        np.testing.assert_allclose(q[np.searchsorted(ids, visits)],
                                   [list(map(float.fromhex, row[1:])) for row in rows],
                                   atol=1e-12, rtol=0)
        order = ids[np.lexsort((ids, q.max(1)))[::-1]].tolist()
        base = set(pool)
        assert [w for w in order if w in base] == pool
        assert pack(arms[arm][-1], 0) == order[0]
        witnesses = list(triples(pool[:115], truth))
        assert witnesses and all(max(ranks) == 115 for _, ranks in witnesses)
        assert not list(triples(pool[:114], truth))
        print('boundary choices', len(witnesses), 'first', witnesses[0], 'last', witnesses[-1])
        print('arm', arm, 'unexpanded minimum prefix', minimum_prefix(pool, truth),
              'original in first 154', len(base.intersection(order[:154])))
        for label, group in [('initial', pool), ('expanded only', [w for w in order if w not in base]),
                             ('first 24 initial', pool[:24]), ('distinct', distinct(order, 24)),
                             ('first 154 initial', pool[:154])]:
            assert len(group) >= 24
            print(label, len(group), cover(group, truth))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
