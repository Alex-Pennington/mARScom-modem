# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound lag-only changes to the neighbor score on fixed lists."""
from scipy.optimize import linprog
from training604eh import np, Path, sys, scores
from joint604eg import digits


def parts(z):
    pos = np.arange(40)
    delta = abs(pos[:, None] - pos)
    mass = np.maximum(0., 9-delta).sum(1) - 9
    terms = []
    for k in range(1, 9):
        scale = (9-k)*(1/mass[k:] + 1/mass[:-k])
        cross = (z[:, k:]*z[:, :-k].conj()).real
        terms.append(np.einsum("ntf,t->nf", cross, scale))
    return np.stack(terms, axis=1)


def gaps(d, j):
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        c, u, t = z['corr'], z['used'], int(z['target'])
    with np.load(d/f'eh-4803416-{j}.npz') as z:
        pool, saved = z['words'], z['scores']
        assert int(z['target']) == t
    assert np.array_equal(np.flatnonzero(u.any(0)), [5 if j == 2 else 6, 7])
    labels = digits((np.r_[pool, t][:, None] >> np.arange(40)) & 1)
    data = c[:, u.any(0), :].transpose(0, 2, 1)[np.arange(40), labels]
    terms = parts(data)
    ref = scores(c, u, np.array([t]))
    np.testing.assert_allclose(terms.sum((1, 2)), np.r_[saved, ref], atol=1e-9, rtol=1e-12)
    wrong = pool != t
    return terms[:-1][wrong] - terms[-1], pool[wrong] ^ t


def bound(g):
    # Minimize the strongest rival advantage at fixed total lag weight.
    n, k = g.shape
    assert n and k and np.isfinite(g).all()
    result = linprog(np.r_[np.zeros(k), 1.], A_ub=np.c_[g, -np.ones(n)],
                     b_ub=np.zeros(n), A_eq=[np.r_[np.ones(k), 0.]], b_eq=[k],
                     bounds=[(0, None)]*k+[(None, None)], method='highs')
    assert result.success, result.message
    w = np.maximum(result.x[:-1], 0.)
    w *= k/w.sum()
    p = np.maximum(-result.ineqlin.marginals, 0.)
    p /= p.sum()
    lower, upper = k*(p @ g).min(), (g @ w).max()
    assert abs(lower-upper) < 1e-6
    return lower, upper, w, p


def report(d):
    a, b = (gaps(d, j) for j in (2, 6))
    for label, (g, errors) in [('2', a), ('6', b), ('both', (np.vstack((a[0], b[0])),
                                                            np.r_[a[1], b[1]]))]:
        assert g.shape[1:] == (8, 2)
        show(label, g.sum(2), errors)
        show(label+' split', g.reshape(len(g), 16), errors)


def show(label, g, errors):
    lo, hi, w, p = bound(g)
    print(label, len(g), 'default', g.sum(1).max(), 'bounds', lo, hi)
    print('weights', w, 'dual', p @ g)
    print('support: index, mass, errors',
          [(int(i), float(p[i]), int(errors[i]).bit_count()) for i in np.flatnonzero(p)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
