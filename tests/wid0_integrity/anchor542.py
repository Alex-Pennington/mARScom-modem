# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold target samples out of shared frequency selection. Each neighbor
profiles two independent complex quadratic gains. Use the common minimizer
of equally weighted fractional residuals, then refit on the target. Compare
eight new matched noise draws per fixed lock. Require an additional B1 win,
no lost correct winners, no worsened word and preservation of all four
original correct centers. Reject on a grid boundary. Diagnostic only.
"""
from rotation542 import CASES, np, receiver, shifted, reference, matrix, times, profile, score
from bracket542 import trace, grid, passes, root, draws


def choose(s, i, band, delay, f):
    tau = trace(s, None)
    sweep = np.arange(-24, 25)/8
    curves = []
    for j in (i-1, i+1):
        old = passes(s, j, root, 'stock')
        assert len(set(old)) == 1
        neighbor = grid(s, j, root, 'stock')
        model = shifted(neighbor, band, f, delay, tau[j]-tau[i])
        x = matrix(model, old[0])
        y = model.y[1]
        t = times(model)
        curve = [profile(x, y, t, 2, np.array([a]))[1] for a in sweep]
        curves.append(curve)
    k = np.argmin(np.mean(curves, axis=0))
    print(s, 'side Hz', sweep[np.argmin(curves, axis=1)], 'joint Hz', sweep[k], flush=True)
    if k in (0, len(sweep)-1):
        return None
    return sweep[k]


def test(s, i, first):
    z, base, band, delay, f = receiver(s, i)
    hz = choose(s, i, band, delay, f)
    model = shifted(z, band, f, delay, 0)
    x = model.bank.mean(1).sum(0).T
    targets = draws(s, i, z, first, f)
    winners = []
    for y in targets[:, 1]:
        row = []
        for delta in (0., hz if hz is not None else 0.):
            _, _, g = profile(x, y, times(model), 2, np.array([delta]))
            _, w = score(model, g, y)
            row.append(w)
        winners.append(row)
    truth = reference(s, i)
    errors = np.array([[int(w^truth).bit_count() for w in row] for row in winners])
    a, b = errors[1:].T
    print(s, first, 'original then fresh', errors.tolist(), flush=True)
    return int(sum((a>0)&(b==0))), hz is not None and bool(np.all(errors[:,1] <= errors[:,0]))


if __name__ == '__main__':
    results = [test(s, i, 5425001+20*k) for k, (s, i) in enumerate(CASES)]
    print(results, 'pass', results[0][0] > 0 and all(ok for _, ok in results))
