# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional WID 0 interval predictive costs. Lower is better.
The list has seen the full word. Only gain estimation is cross-fitted.
Use fixed candidate-specific designs and the earlier agreed word's scale.
"""
from time import process_time
import numpy as np
from alignment549 import anchors, corrected, shifted, read, trace, BAND
from challenge549 import cases, shortlist, reference
from kernel547 import stock, root, passes, times, matrix, sections, design, white, gram
from margin549 import models

TIMINGS = (1, 0, 2)
# draw: index of fixed challenger, timing index, training parity, omissions
PROBES = {5481006: (3, 2, 0, [23]), 5471002: (2, 0, 1, [17, 10, 12]),
          5481007: (1, 1, 0, [30])}


def history_scale(p, phase, lag, freq, prior):
    old = stock.grid(p.seed, p.block-1, root, 'stock')
    words = passes(p.seed, p.block-1, root, 'stock')
    assert len(set(words)) == 1
    tau = trace(p.seed, None)
    carrier = read(p.seed).frequency
    model = shifted(old, BAND, carrier, lag, phase+tau[p.block-1]-tau[p.block])
    wave = matrix(model, words[0])
    t = times(old)
    obs = old.y[1]*np.exp(-2j*np.pi*(freq-carrier)*(t-2)*1280/4800)
    basis = np.polynomial.legendre.legvander(t, 2)
    X = (wave[:, :, None]*basis[:, None, :]).reshape(len(t), 6)
    data = sections(old, np.column_stack([X, obs]), freq)
    beta, _, rank, _ = np.linalg.lstsq(data[:, :-1], data[:, -1], rcond=None)
    assert rank == 6
    err = data[:, -1]-data[:, :-1]@beta
    scale = np.vdot(err, err).real/(len(err)-rank)
    power = np.mean(abs(basis@beta.reshape(2, 3).T)**2)
    np.testing.assert_allclose(scale/power, prior[1], rtol=1e-9)
    return scale


def fixtures():
    cache = {}
    for n, p, h, y in cases():
        group, support, full = shortlist(p, h, y)
        if not support or full.min() <= 1e-7:
            print(n, 'abstain', support, full.round(3), flush=True)
            continue
        if p.seed not in cache:
            phase, lag = anchors(p, h[0][0][0].lag)[-1]
            bank, f, rot, prior = corrected(p, h, phase, lag)
            scale = history_scale(p, phase, lag, f, prior)
            cache[p.seed] = bank, f, rot, prior, scale
        bank, f, rot, prior, scale = cache[p.seed]
        yield n, p, group, bank, y*rot, f, prior, scale


def prior_normal(prior):
    hist, penalty = prior
    base = hist.copy()
    base[:-1, :-1] += penalty*np.eye(len(base)-1)
    return base


def masks(z, side):
    i = np.arange(z.y.shape[1])
    k = i+z.start
    test = i//96 % 2 != side
    train = ~test & (i%96 >= z.guard) & (i%96 < 96-z.guard)
    digit = np.arange(40)[:, None]
    allowed = (k < 64*digit-z.guard) | (k >= 64*(digit+1)+z.guard)
    allowed = np.vstack([allowed, np.ones(len(i), bool)])
    return k//64, test, train, allowed


def normals(data, base, f, index, train, allowed):
    # For a test digit and a second deletion, the retained part of each
    # training interval is contiguous. Cache its four possible trimmings.
    out = np.broadcast_to(base, (40, 41, *base.shape)).copy()
    for digit in np.unique(index[train]):
        rows = np.flatnonzero(train & (index == digit))
        options, lookup = np.unique(allowed[:, rows], axis=0, return_inverse=True)
        blocks = np.empty((len(options), len(options), *base.shape), complex)
        for a, left in enumerate(options):
            for b, right in enumerate(options):
                used = rows[left & right]
                assert np.all(np.diff(used) == 1)
                blocks[a, b] = gram(data[used], f) if len(used) else 0
        out += blocks[lookup[:40, None], lookup[None, :]]
    return out


def costs(z, y, f, prior, scale, side, wave, check=()):
    data = np.column_stack([design(wave, times(z)), y])
    index, test, train, allowed = masks(z, side)
    normal = normals(data, prior_normal(prior), f, index, train, allowed)
    values = np.zeros((41, 40, 3))
    for j in np.unique(index[test]):
        rows = np.flatnonzero(test & (index == j))
        assert np.all(np.diff(rows) == 1)
        w = white(len(rows), f)
        held = w@data[rows]
        X, obs = held[:, :-1], held[:, -1]
        A, b = normal[j, :, :-1, :-1], normal[j, :, :-1, -1:]
        coef = np.linalg.solve(A, b)
        residual = obs-(X@coef)[..., 0]
        fixed = (abs(residual)**2).sum(1)/scale
        # (I + X A^-1 X*)^-1 by Woodbury, in whitened coordinates.
        post = A+X.conj().T@X
        q = residual@X.conj()
        update = np.linalg.solve(post, q[..., None])[..., 0]
        reduction = (q.conj()*update).real.sum(1)/scale
        det = np.linalg.slogdet(post)[1]-np.linalg.slogdet(A)[1]
        assert det.min() >= -1e-8 and (fixed-reduction).min() >= -1e-8
        values[:, j] = np.column_stack([fixed, fixed-reduction, fixed-reduction+det])
        for drop in check:
            if j == drop:
                continue
            keep = train & allowed[j] & allowed[drop]
            raw = np.vstack([white(len(r), f)@data[r] for i in np.unique(index[keep])
                             for r in [np.flatnonzero(keep & (index == i))]])
            N = prior_normal(prior)+raw.conj().T@raw
            np.testing.assert_allclose(N, normal[j, drop], atol=1e-8)
            H = data[rows, :-1]
            err = y[rows]-H@np.linalg.solve(N[:-1, :-1], N[:-1, -1])
            W = np.linalg.inv(w)
            noise = W@W.conj().T
            total = noise + H@np.linalg.solve(N[:-1, :-1], H.conj().T)
            d = np.vdot(err, np.linalg.solve(total, err)).real/scale
            penalty = np.linalg.slogdet(total)[1]-np.linalg.slogdet(noise)[1]
            np.testing.assert_allclose([d, d+penalty], values[drop, j, 1:], atol=1e-7, rtol=1e-8)
    return values


def summarize(gaps):
    # Last row holds the fit without a second deletion.
    nominal = gaps[-1].sum(0)
    deletion = nominal-gaps[-1]
    nested = gaps[:-1].sum(1)-gaps[np.arange(40), np.arange(40)]
    return np.vstack([nominal, deletion, nested])


def run():
    for n, p, group, bank, grid, f, prior, scale in fixtures():
        start = process_time()
        probe, timing, parity, drops = PROBES.get(n, (None, None, None, []))
        results = []
        for z, j in zip(bank, TIMINGS):
            waves = models(z, group)[1]
            for side in (0, 1):
                focus = j == timing and side == parity
                scores = [costs(z, grid[j], f, prior, scale, side, wave,
                                [40, *drops] if focus and i in (0, probe) else [])
                          for i, wave in enumerate(waves)]
                gaps = np.stack([summarize(v-scores[0]) for v in scores[1:]])
                if focus:
                    print(n, 'dense checked', [40, *drops], 'nominal and refits',
                          gaps[probe-1, [0]+[41+k for k in drops]].round(5).tolist(), flush=True)
                results.append(gaps)
        a = np.stack(results)
        print(n, 'scale', scale, 'errors', [(word^reference(p.seed,p.block)).bit_count()
                                            for word in group], flush=True)
        for title, part in [('nominal', a[:, :, :1]), ('delete', a[:, :, 1:41]),
                            ('refit', a[:, :, 41:])]:
            print(title, 'minimum', part.min((0, 2)).round(3).tolist(),
                  'failures', (part <= 1e-7).sum((0, 2)).tolist(), flush=True)
        print('CPU excluding setup', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
