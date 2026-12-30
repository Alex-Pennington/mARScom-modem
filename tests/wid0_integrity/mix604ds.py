# SPDX-License-Identifier: GPL-3.0-or-later
"""Intersect per-rival inequalities. Truth is used only to bound feasibility."""
from reach604dq import Path, sys, np, union, rescore
from oracle604do import CASES
from grid604dr import order_words
from rival604br import soft_metric

EXTRA = (4906657, 6)
EPS = 1e-10


def normalize(x):
    span = np.ptp(x, axis=0)
    assert np.isfinite(x).all() and (span > 0).all()
    return (x-x.min(0))/span


def bounds(values, i):
    assert values.shape[1] == 2 and np.isfinite(values).all()
    low, high, a, b = 0., 1., None, None
    for j, (fit, soft) in enumerate(values[i]-values):
        if i == j:
            continue
        slope = soft-fit
        if slope > 0:
            x = (EPS-fit)/slope
            if x > low:
                low, a = x, j
        elif slope < 0:
            x = (EPS-fit)/slope
            if x < high:
                high, b = x, j
        elif fit < EPS:
            return np.inf, -np.inf, j, j
    if low <= high:
        w = (low+high)/2
        s = values @ np.array([1-w, w])
        assert s[i] - np.delete(s, i).max() >= EPS-1e-14
    return low, high, a, b


def data(d, seed, j):
    with np.load(d/f'dq-{seed}-{j}.npz') as z, np.load(d/f'dr-{seed}-{j}.npz') as r:
        assert int(z['target']) == int(r['target']) and int(z['winner']) == int(r['words'][-1])
        np.testing.assert_array_equal(z['right'], r['words'][:-2])
        words, q = order_words(r['words'].tolist(), r['values'])
        bits = (np.array(words)[:, None] >> np.arange(40)) & 1
        soft = soft_metric(bits, rescore(z['corr'], union(z['used']), z['first']))
        source = set(z['right'].tolist())
        assert sorted(source, key=lambda w: (soft[words.index(w)], w),
                      reverse=True) == z['right'].tolist()
        fit = np.array([max(q[w]) for w in words])
        return words, normalize(np.column_stack((fit, soft))), words.index(int(z['target']))


def report(d):
    lo, hi = 0., 1.
    for seed, (blocks, _) in CASES.items():
        for j in blocks:
            words, scores, i = data(d, seed, j)
            l, h, a, b = bounds(scores, i)
            if (seed, j) != EXTRA:
                lo, hi = max(lo, l), min(hi, h)
            gap = scores-scores[i]
            print(seed, j, 'dominators', int((gap > EPS).all(1).sum()),
                  'low/high', round(l, 9), round(h, 9),
                  [(k+1, (words[k]^words[i]).bit_count(), gap[k].round(9).tolist())
                   for k in (a, b) if k is not None])
    print('six', lo, hi)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
