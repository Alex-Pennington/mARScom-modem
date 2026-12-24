# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate gain changes from evaluation weighting on identical lists.
Hybrid scores use the gain of one model, scale and precision of the
evaluation model. Hybrids are attribution tools only."""
from cov518 import np, whitener, lock, apply
from phase517 import train, score, repair
from predict517 import capture, panel, inputs, shift, offsets, rank, words, modes, read, digits
from train516 import held

targets = [panel[j] for j in (2, 3, 1)]+[(repair, 7)]
controls = panel[7:12]


def models(v, A, transforms):
    raw, _, penalty = rank(v, A, lambda x: x)
    order = np.argsort(-raw)[:16]
    X = (words(v)[order] @ A)[:, :, None]*modes(v).T
    models = [(X, v.y[1], penalty)]
    for transform in transforms:
        weighted, _, p = rank(v, A, transform)
        design = np.stack([transform(col) for col in X.transpose(2, 0, 1)], axis=2)
        y = transform(v.y[1])
        H = design.conj().transpose(0, 2, 1)
        b = H @ y
        gain = np.linalg.solve(H @ design+p*np.eye(3), b[..., None])
        check = (b.conj()*gain[..., 0]).real.sum(1)/np.vdot(y, y).real
        assert np.max(abs(check-weighted[order])) < 1e-8
        models.append((design, y, p))
    return order, models


def cross(models, bins, arms):
    result = np.zeros((len(arms), 4, 16))
    for origin in range(4):
        edges = sorted(set([0, *range(origin, 40, 4), 40]))
        for left, right in zip(edges, edges[1:]):
            test = (bins >= left) & (bins < right)
            estimates = [train(X, y, bins, left, right, 1, p) for X, y, p in models]
            for index, (gain_model, evaluation) in enumerate(arms):
                X, y, _ = models[evaluation]
                _, P, scale = estimates[evaluation]
                result[index, origin] += score(X[:, test], y[test], estimates[gain_model][0], P, scale)
    assert np.isfinite(result).all()
    return result


def compare(v, adj, transforms, arms):
    bank = shift(v)
    bins = np.searchsorted(v.lo, np.arange(v.count), side='right')-1
    results = []
    for k in offsets(v, adj, bank)[1:]:
        order, paths = models(v, bank(k), transforms)
        scores = cross(paths, bins, arms)
        results.append((order, scores))
    return results


def report(t, i, z, results, arms):
    bits, _, corr, used = read(t, i)
    stock = digits(bits)[1]
    print(t[0], t[2], i, 'stock', int(z.errors[z.ini]), flush=True)
    for j, arm in enumerate(arms):
        scores = [s[j] for _, s in results]
        ranks = [row.argmax(1) for row in scores]
        winners = [order[row] for (order, _), row in zip(results, ranks)]
        gaps = [s[:, 0]-s[:, 1] for s in scores]
        same = len(set(np.ravel(winners))) == 1
        pick = winners[0][0] if same else z.ini
        confirm = held(corr, used, stock, z.d[pick])[1]
        print(arm, 'ranks', (np.array(ranks)+1).tolist(), 'min/max #1-2',
              np.round([np.min(gaps), np.max(gaps)], 4).tolist(),
              'errors', np.unique(z.errors[winners]).tolist(),
              'unanimous', same, 'proposal margin', round(confirm, 6), flush=True)


def audit(t, i):
    z, adj = capture(t, i)
    target = lock(t, i, z, adj)
    W = [whitener(target, 12, load) for load in (.001, 0.)]
    transforms = [lambda x, w=w: apply(x, w) for w in W]
    arms = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 2)]
    report(t, i, z, compare(inputs(z), adj, transforms, arms), arms)


if __name__ == '__main__':
    for key, block in targets+controls:
        audit(key, block)
