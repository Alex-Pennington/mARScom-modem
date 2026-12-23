# SPDX-License-Identifier: GPL-3.0-or-later
"""Vary fold origins without wrapping across block boundaries.
Split the effect of guarding into scale, gain, and covariance terms.
Raw #1 minus raw #2. All intervening scores use the same test samples."""
from predict517 import np, capture, inputs, shift, offsets, rank, words, modes, folds
from native516 import last, other
from swap516 import draw

repair = (5172141, 5171190, 5173004, 2, 6, 7)


def train(X, y, bins, left, right, guard, penalty):
    mask = (bins < left-guard) | (bins >= right+guard)
    D = X[:, mask]
    H = D.conj().transpose(0, 2, 1)
    P = H @ D + penalty*np.eye(3)
    g = np.linalg.solve(P, (H @ y[mask])[..., None])
    costs = (abs(y[mask]-(D @ g)[..., 0])**2).sum(1) + penalty*(abs(g)**2).sum((1, 2))
    return g, P, costs.min()/mask.sum()


def score(F, y, gain, P, scale):
    r = y - (F @ gain)[..., 0]
    adj = F.conj().transpose(0, 2, 1)
    joint = P + adj @ F
    b = adj @ r[..., None]
    q = (b.conj()*np.linalg.solve(joint, b)).sum((1, 2)).real
    return (q-(abs(r)**2).sum(1))/scale - np.linalg.slogdet(joint)[1] + np.linalg.slogdet(P)[1]


def phases(X, y, bins, penalty, origin):
    edges = sorted(set([0, *range(origin, 40, 4), 40]))
    parts = []
    for left, right in zip(edges, edges[1:]):
        mask = (bins >= left) & (bins < right)
        unguarded, U, a = train(X, y, bins, left, right, 0, penalty)
        guarded, G, b = train(X, y, bins, left, right, 1, penalty)
        # Sequential decomposition. Intermediate combinations are diagnostic.
        parts.append([score(X[:, mask], y[mask], *params) for params in
                      [(unguarded, U, a), (unguarded, U, b), (guarded, U, b), (guarded, G, b)]])
    return np.array(parts)


def audit(t):
    z, adj = capture(t, 7)
    v = inputs(z)
    bank = shift(v)
    bins = np.searchsorted(v.lo, np.arange(v.count), side='right')-1
    for k in offsets(v, adj, bank)[1:]:
        A = bank(k)
        s, _, penalty = rank(v, A, lambda x: x)
        order = np.argsort(-s)[:16]
        X = (words(v)[order] @ A)[:, :, None] * modes(v).T
        all_scores = [phases(X, v.y[1], bins, penalty, j) for j in range(4)]
        for guard in (0, 1):
            ref, _ = folds(X, v.y[1], bins, penalty, guard)
            assert np.max(abs(all_scores[0][:, guard*3]-ref[:, 1])) < 1e-9
        scores = np.array([a.sum(0) for a in all_scores])
        gaps = scores[:, :, 0]-scores[:, :, 1]
        terms = all_scores[0][:, :, 0]-all_scores[0][:, :, 1]
        totals = scores[:, -1].mean(0)
        print(t[2], round(float(k), 5), 'guarded ranks', (1+scores[:, -1].argmax(1)).tolist(),
              'gaps', gaps[:, -1].round(4).tolist(), 'average rank/errors',
              int(totals.argmax()+1), int(z.errors[order[totals.argmax()]]),
              'scale,gain,cov', np.diff(gaps[0]).round(5).tolist(),
              'guard effects', (terms[:, -1]-terms[:, 0]).round(4).tolist(), flush=True)


if __name__ == '__main__':
    for key in (last, other, draw, repair):
        audit(key)
