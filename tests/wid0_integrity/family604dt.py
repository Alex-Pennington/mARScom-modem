# SPDX-License-Identifier: GPL-3.0-or-later
"""Primal and dual bounds over ten fixed metrics on frozen proposal sets."""
from scipy.optimize import linprog

from mix604ds import np, data, normalize, CASES, EXTRA, union, rescore, soft_metric, Path, sys
from digit604bv import digits, coherent, project, best


def matrix(d, seed, j):
    words, old, i = data(d, seed, j)
    with np.load(d/f'dq-{seed}-{j}.npz') as z:
        q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
        c, used, first = z['corr'], z['used'], z['first']
    with np.load(d/f'dr-{seed}-{j}.npz') as z:
        initial = int(z['words'][-2])
    refined = best(rescore(c, used, first))
    np.testing.assert_array_equal(refined, (initial >> np.arange(40)) & 1)
    bits = (np.array(words)[:, None] >> np.arange(40)) & 1
    encoded = digits(bits)
    cols = [np.array([q[w] for w in words]), old[:, 0]]
    for mask in (used, union(used)):
        for labels in (first, digits(refined[None])[0]):
            m = coherent(c, mask, labels)
            soft = rescore(c, mask, labels)
            np.testing.assert_allclose(project(m), soft, atol=1e-10, rtol=0)
            cols.extend((m[np.arange(40), encoded].sum(1), soft_metric(bits, soft)))
    values = normalize(np.column_stack(cols))
    np.testing.assert_allclose(values[:, [1, 7]], old, atol=1e-12, rtol=0)
    return np.delete(values[i]-values, i, axis=0)


def bound(g):
    # Maximize m with G w >= m. Any convex combination of rival
    # constraints gives an upper bound via its largest coordinate.
    n, k = g.shape
    assert n and k and np.isfinite(g).all()
    opt = linprog(np.r_[np.zeros(k), -1.], A_ub=np.c_[-g, np.ones(n)],
                  b_ub=np.zeros(n), A_eq=[np.r_[np.ones(k), 0.]], b_eq=[1.],
                  bounds=[(0., None)]*k+[(None, None)], method='highs-ds',
                  options={'primal_feasibility_tolerance': 1e-10,
                           'dual_feasibility_tolerance': 1e-10})
    assert opt.success, opt.message
    w = np.maximum(0., opt.x[:-1])
    y = np.maximum(0., -opt.ineqlin.marginals)
    w /= w.sum()
    y /= y.sum()
    lower, upper = (g @ w).min(), (y @ g).max()
    assert -1e-12 <= upper-lower <= 1e-9
    return lower, upper, w, y


def report(d):
    calls = {(s, j): matrix(d, s, j) for s, (blocks, _) in CASES.items() for j in blocks}
    groups = {'4808480/0': [(4808480, 0)], '4906657/6': [EXTRA],
              'six': [k for k in calls if k != EXTRA], 'all': list(calls)}
    for name, keys in groups.items():
        g = np.vstack([calls[k] for k in keys])
        lo, hi, w, y = bound(g)
        print(name, 'interval', lo, hi, 'weights', w.round(8).tolist())
        print('support', [(keys[i//1536], int(i%1536), round(float(y[i]), 8))
                          for i in np.flatnonzero(y > 1e-10)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
