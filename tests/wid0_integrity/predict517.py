# SPDX-License-Identifier: GPL-3.0-or-later
"""Original-list WID 0 scoring with contiguous training exclusions.
Freeze the raw top 16 at each timing. Truth only enters the audit."""
import numpy as np
from compare515 import inputs, shift, offsets, previous
from spectrum513 import rank, modes, words
from native516 import cached, cases, read, digits
from swap516 import fresh

panel = fresh + cases + [((5136108, 5135113, n, 3, 8, 8), 8)
                         for n in (5137003, 5138004)]


def capture(t, i):
    z, adj = previous(t[2]) if t[2] in (5137003, 5138004) else cached(t, i)
    assert np.array_equal(digits(read(t, i)[0])[1], z.d[z.ini])
    return z, adj


def direct(X, y, train, test, penalty, scale):
    # Augmented least squares and singular vectors of the held-out
    # matrix in posterior coordinates, independent of normal equations.
    design = np.vstack((X[train], np.sqrt(penalty)*np.eye(3)))
    target = np.r_[y[train], np.zeros(3)]
    gain = np.linalg.lstsq(design, target, rcond=None)[0]
    R = np.linalg.qr(design, mode='r')
    U, s, _ = np.linalg.svd(np.linalg.solve(R.T, X[test].T).T, full_matrices=False)
    residual = y[test] - X[test] @ gain
    energy = np.vdot(residual, residual).real
    reduction = np.sum(abs(U.conj().T @ residual)**2 * s**2/(1+s**2))
    return np.array([-energy/scale, -(energy-reduction)/scale - np.log1p(s**2).sum()])


def folds(X, y, bins, penalty, guard, check=False):
    # Variance scale is common to all paths in a fold. Compute from
    # training only, using the best penalized residual on this list.
    terms = []
    worst = 0.
    for start in range(0, 40, 4):
        test = (bins >= start) & (bins < start+4)
        train = (bins < start-guard) | (bins >= start+4+guard)
        D, F = X[:, train], X[:, test]
        H = D.conj().transpose(0, 2, 1)
        precision = H @ D + penalty*np.eye(3)
        rhs = H @ y[train]
        gain = np.linalg.solve(precision, rhs[..., None])
        fitted = (rhs.conj() * gain[..., 0]).sum(1).real
        scale = (np.vdot(y[train], y[train]).real - fitted.max()) / train.sum()
        assert scale > 0
        residual = y[test] - (F @ gain)[..., 0]
        energy = (abs(residual)**2).sum(1)
        # Woodbury and determinant lemma for I + F precision^-1 F*.
        adjoint = F.conj().transpose(0, 2, 1)
        joined = precision + adjoint @ F
        r = adjoint @ residual[..., None]
        reduction = (r.conj()*np.linalg.solve(joined, r)).sum((1, 2)).real
        logdet = np.linalg.slogdet(joined)[1] - np.linalg.slogdet(precision)[1]
        scores = np.stack([-energy/scale, -(energy-reduction)/scale - logdet])
        if check:
            for j, path in enumerate(X):
                ref = direct(path, y, train, test, penalty, scale)
                worst = max(worst, float(abs(scores[:, j]-ref).max()))
            assert worst < 1e-8
        terms.append(scores)
    return np.array(terms), worst


def evaluate(view, A, check=False):
    s, _, penalty = rank(view, A, lambda x: x)
    order = np.argsort(-s)[:16]
    X = (words(view)[order] @ A)[:, :, None] * modes(view).T
    bins = np.searchsorted(view.lo, np.arange(view.count), side='right')-1
    assert np.array_equal(np.unique(bins), np.arange(40))
    rows, errors = zip(*(folds(X, view.y[1], bins, penalty, guard, check)
                         for guard in (0, 1)))
    return order, np.concatenate(rows, axis=1), max(errors)


def audit(t, i):
    z, adj = capture(t, i)
    v = inputs(z)
    bank = shift(v)
    for k in offsets(v, adj, bank)[1:]:
        order, terms, err = evaluate(v, bank(k), check=True)
        scores = terms.sum(0)
        winners = np.r_[0, scores.argmax(1)]
        print(t[0], t[2], i, int(z.errors[z.ini]), 'winner ranks', (winners+1).tolist(),
              'errors', z.errors[order[winners]].tolist(),
              'gap12', (scores[:, 0]-scores[:, 1]).round(3).tolist(),
              'gap15', (scores[:, 0]-scores[:, 4]).round(3).tolist(),
              'check', err, flush=True)


if __name__ == '__main__':
    for key, block in panel:
        audit(key, block)
