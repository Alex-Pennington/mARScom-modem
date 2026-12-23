# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the first guard with substituting clean synthetic observations.
Also score every interval with the same exclusion radius, removing the
arbitrary grouping origin. Fixed top 16. Clean data only in attribution."""
from phase517 import train, score, repair, last, other, draw
from predict517 import capture, panel, inputs, offsets, shift, modes, words, rank, np, read, digits
from train516 import held


def individual(X, y, bins, penalty, guard):
    # Prefix statistics reduce the 40-by-16 refits to 3x3 solves.
    def prefix(values):
        return np.concatenate([np.zeros_like(values[:, :1]), values.cumsum(axis=1)], axis=1)

    gram = prefix(X.conj()[:, :, :, None]*X[:, :, None, :])
    cross = prefix(X.conj()*y[None, :, None])
    power = np.r_[0., np.cumsum(abs(y)**2)]
    values = []
    for j in range(40):
        lo, hi = np.searchsorted(bins, [j-guard, j+guard+1])
        P = gram[:, -1]-(gram[:, hi]-gram[:, lo])+penalty*np.eye(3)
        h = cross[:, -1]-(cross[:, hi]-cross[:, lo])
        g = np.linalg.solve(P, h[..., None])
        best = (h.conj()*g[..., 0]).sum(1).real.max()
        scale = (power[-1]-(power[hi]-power[lo])-best)/(len(y)-(hi-lo))
        assert scale > 0
        if j in (0, 4, 19, 39):
            ref = train(X, y, bins, j, j+1, guard, penalty)
            for a, b in zip((g, P, scale), ref):
                np.testing.assert_allclose(a, b, rtol=1e-8, atol=1e-9)
        values.append(score(X[:, bins == j], y[bins == j], g, P, scale))
    return np.array(values)


def edge(X, y, clean, bins, penalty):
    # Guard changes only the first fold here. Keep its test observations,
    # alternatives and unguarded training-only variance fixed.
    mask = bins < 4
    fit, P, scale = train(X, y, bins, 0, 4, 0, penalty)
    removed, Q, _ = train(X, y, bins, 0, 4, 1, penalty)
    replace = np.where(bins == 4, clean, y)
    substitute, _, _ = train(X, replace, bins, 0, 4, 0, penalty)
    def gap(observed, gain, precision):
        s = score(X[:, mask], observed[mask], gain, precision, scale)
        return s[0]-s[1]
    return [gap(observed, gain, precision) for observed in (y, clean)
            for gain, precision in ((fit, P), (substitute, P), (removed, Q))]


def audit(t, i):
    z, adj = capture(t, i)
    v = inputs(z)
    bank = shift(v)
    bins = np.searchsorted(v.lo, np.arange(v.count), side='right')-1
    bits, _, corr, used = read(t, i)
    stock = digits(bits)[1]
    for k in offsets(v, adj, bank)[1:]:
        A = bank(k)
        s, _, penalty = rank(v, A, lambda x: x)
        order = np.argsort(-s)[:16]
        X = (words(v)[order] @ A)[:, :, None]*modes(v).T
        scores = np.stack([individual(X, v.y[1], bins, penalty, guard).sum(0)
                           for guard in (0, 1)])
        winners = order[scores.argmax(1)]
        margins = [held(corr, used, stock, v.d[j])[1] for j in winners]
        print(t[0], t[2], i, 'stock', int(z.errors[z.ini]), 'ids', winners.tolist(),
              'err', z.errors[winners].tolist(), 'confirmation', np.round(margins, 5).tolist(),
              'gaps', (scores[:, 0]-scores[:, 1]).round(4).tolist(), flush=True)
        if i == 7 and t in (last, other, draw, repair):
            print('edge', np.round(edge(X, v.y[1], z.y[3], bins, penalty), 4).tolist(), flush=True)


if __name__ == '__main__':
    for key, block in panel+[(repair, 7)]:
        audit(key, block)
