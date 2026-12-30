# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact label-assisted coverage bound for contiguous arcs on a circular word."""
from reach604ci import Path, sys, np, scores, explained, splice


def cover(ids, truth, bits=40):
    """Min errors by run budget, allowing any start, repeated sources and empty arcs."""
    wrong = ((np.asarray(ids)[:, None]^truth) >> np.arange(bits)) & 1
    stuck = np.flatnonzero(wrong.all(0)).tolist()
    c = np.cumsum(np.pad(np.tile(wrong, (1, 2)), ((0, 0), (1, 0))), axis=1)
    arcs = np.array([(c[:, i:i+bits+1]-c[:, i:i+1]).min(0) for i in range(bits)])
    # dp[start,length] covers the given span, adding one final run per step.
    dp = arcs.copy()
    losses = [int(dp[:, -1].min())]
    starts = np.arange(bits)
    for _ in range(1, bits):
        nxt = np.full_like(dp, bits+1)
        for split in range(bits+1):
            cost = dp[:, split, None]+arcs[(starts+split)%bits, :bits+1-split]
            np.minimum(nxt[:, split:], cost, out=nxt[:, split:])
        dp = nxt
        losses.append(int(dp[:, -1].min()))
        if len(losses) >= 3 and losses[-1] == len(stuck):
            break
    assert losses[-1] == len(stuck)
    return stuck, losses


def minimum_prefix(pool, t):
    lo, hi = 0, len(pool)+1
    while hi-lo > 1:
        mid = (lo+hi)//2
        if cover(pool[:mid], t)[1][2] == 0:
            hi = mid
        else:
            lo = mid
    return hi if hi <= len(pool) else None


def diverse(pool, size):
    # Label-free. Greedily maximize distance to the nearest selected
    # word. Break ties by the original score order.
    chosen = [pool[0]]
    best = np.full(len(pool), 41)
    while len(chosen) < size:
        dist = np.array([int(x).bit_count() for x in pool^chosen[-1]])
        best = np.minimum(best, dist)
        assert best.max() > 0
        chosen.append(pool[best.argmax()])
    return chosen


def report(d):
    combined = {}
    for arm in (0, 1):
        with np.load(d/f'predict604ci-{arm}.npz') as a:
            ids, t = a['ids'], int(a['truth'])
            x, energy = a['stats'][:-1], a['energy']
        assert t not in ids and len(x) == len(ids) == 8095
        native = explained(x).sum(1)/energy.sum(0)
        for name, q in [('native', native), ('mean', scores(x, energy)['mean'])]:
            pool = ids[np.lexsort((ids, q.max(1)))[::-1]]
            assert splice(pool, t) == (2, 25)
            print(arm, name, 'minimum prefix', minimum_prefix(pool, t),
                  'diverse 24', cover(diverse(pool, 24), t))
            for k in (8, 24, 64, len(ids)):
                stuck, losses = cover(pool[:k], t)
                assert losses[1] == splice(pool[:k], t)[0]
                print(arm, name, k, 'unanimous wrong', stuck, 'losses', losses)
                if k == 24:
                    combined[arm, name] = set(pool[:k])
    for label, group in [('arm 0', [combined[0, a] for a in ('native', 'mean')]),
                         ('arm 1', [combined[1, a] for a in ('native', 'mean')]),
                         ('both', list(combined.values()))]:
        union = sorted(set.union(*group))
        print(label, 'union', len(union), cover(union, t))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
