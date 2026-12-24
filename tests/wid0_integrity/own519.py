# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare stock and proposed words on identical four-way observations.
Audit the leave-one-out decomposition against direct residuals."""
import numpy as np
from pair518 import capture, inputs, read, decide, trial, panel, repair
from project518 import repeat

cases = [trial[0], repeat, trial[1], panel[2], trial[2], trial[3],
         *panel[:2], *panel[3:], (repair, 7)]


def weights(width=8):
    idx = np.arange(40)
    kernel = np.maximum(width+1-abs(idx[:, None]-idx), 0.)
    np.fill_diagonal(kernel, 0)
    # Fit with all neighbors, then omit one more training column at a time.
    masks = np.vstack([np.ones(40), 1-np.eye(40)])
    w = kernel * masks[:, None, :]
    w /= w.sum(axis=2, keepdims=True)
    return w


def terms(corr, used, stock, proposal, width=8, audit=False):
    idx = np.arange(40)
    w = weights(width)
    active = used.any(axis=0)
    obs = corr[:, active, :]
    mask = used[:, active]
    a, b = [obs[idx, :, d] for d in (stock, proposal)]
    g, h = w @ a, w @ b
    scale = np.sum(abs(obs[mask])**2)

    def total(x):
        return (x.real * mask).sum(axis=-1) / scale

    stock_fit = total(2*g.conj()*(b-a))
    proposal_fit = total(2*h.conj()*(b-a))
    correlation = total(2*(h.conj()*b-g.conj()*a))
    energy = total(abs(g)**2-abs(h)**2)
    own = correlation + energy
    if audit:
        def residual(d, gain):
            error = np.broadcast_to(obs, (len(w), *obs.shape)).copy()
            error[:, idx, :, d] -= gain.transpose(1, 0, 2)
            return total((abs(error)**2).sum(-1))
        for left, right, score in [(g,g,stock_fit), (h,h,proposal_fit), (g,h,own)]:
            check = residual(stock,left)-residual(proposal,right)
            np.testing.assert_allclose(check,score,atol=1e-12,rtol=0)
    return np.array([stock_fit, proposal_fit, correlation, energy, own])


def reductions(rows):
    # Each column is a signed gain over stock, normalized by the
    # same full observation energy. Retain the unevaluated baseline too.
    full = rows[0].sum()
    train = rows[1:].sum(1)
    return full, np.array([full-rows[0], train, train-rows[1:].diagonal()])


def compare(t, i):
    z, adj = capture(t, i)
    native = read(t, i)
    j, label, gaps = decide(inputs(z), adj, native)
    if j is None:
        print(t[0], t[2], i, label, int(z.errors[z.ini]), flush=True)
        return
    _, _, corr, used = native
    s, d = z.d[z.ini], z.d[j]
    rows = terms(corr, used, s, d, audit=True)
    reverse = terms(corr, used, d, s)
    np.testing.assert_allclose(reverse, -rows[[1,0,2,3,4]], atol=1e-12, rtol=0)
    omit = np.array([reductions(rows[k])[1] for k in (0,1,4)])
    print(t[0], t[2], i, int(z.errors[z.ini]), int(z.errors[j]),
          'LS', min(gaps)>0, 'scores', rows[:,0].sum(1).round(6).tolist(),
          'minima', omit.min(2).round(6).tolist(),
          'own failures', (omit[-1]<=0).sum(1).tolist(), flush=True)


if __name__ == '__main__':
    for key, block in cases:
        compare(key, block)
