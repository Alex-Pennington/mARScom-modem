# SPDX-License-Identifier: GPL-3.0-or-later
"""Test an independent direct-path list and audit disagreement fallbacks."""
import numpy as np
from list514 import paths
from trend526 import trend, profile, gainfit
from audit525 import read, root, matrix, validate
from fold527 import candidates
from rotate527 import ranks_at_cuts
from route526 import choose


def projected_list(z):
    # Smooth a label-independent gain, then score one dibit at a time with
    # all other intervals marginalized at their uniform waveform mean.
    gain = trend(gainfit(z, z.y[1])[None, :])[0]
    ix = (np.arange(z.y.shape[1]) + z.start) // 64
    X = z.bank[:, :, 0] * gain[ix]
    mu = X.mean(1, keepdims=True)
    residual = z.y[1] - mu.sum(0)
    delta = X - mu
    q = (2 * (delta.conj() * residual).real - abs(delta)**2).sum(2)
    # Check additive approximation against replacing just one mean waveform.
    y = z.y[1]
    prediction = mu.sum(0)[0]
    for i in (0, 19, 39):
        change = ((abs(y - prediction)**2) -
                  abs(y - (prediction - mu[i] + X[i]))**2).sum(1)
        np.testing.assert_allclose(q[i], change, atol=1e-10, rtol=0)
    bits, _, scores = paths(q, 24)
    return bits @ (1 << np.arange(40)), scores


def inspect(seed, block):
    z = read(seed, block)
    lists, words, values, pos = candidates(z)
    extra, metric = projected_list(z)
    added = np.setdiff1d(extra, words)
    extra_fit = profile(z, added, z.y[1:2])[0] if len(added) else np.array([])
    true_fit = profile(z, np.array([z.truth]), z.y[1:2])[0, 0]
    original_rank = int((values > true_fit + 1e-10).sum()) + 1
    extended_rank = original_rank + int((extra_fit > true_fit + 1e-10).sum())
    top = int(added[extra_fit.argmax()]) if len(added) and extra_fit.max() > values[0] else int(words[0])
    where = np.flatnonzero(extra == z.truth)
    # True ranks below are for diagnosis. The fallback uses only receiver inputs.
    first = z.initial in lists[0]
    def predictive_loss(word):
        return validate(z, matrix(z, word), 2).sum()
    advantage = predictive_loss(z.stock) - predictive_loss(z.initial)
    fallback = z.initial if first and advantage > 0 else z.stock
    print(seed, block, choose(seed)[0], 'leader pos', pos+1, 'in first', int(first),
          'predictive advantage', round(advantage, 6), 'stock initial fallback errors',
          [(v ^ z.truth).bit_count() for v in (z.stock, z.initial, fallback)],
          'new count', len(added), 'true state rank', int(where[0] % 24)+1 if len(where) else None,
          'forced ranks', original_rank, extended_rank,
          'errors orig extended soft', [(int(v) ^ z.truth).bit_count() for v in
                                        (words[0], top, extra[metric.argmax()])], flush=True)
    if seed in (5270201, 5270203):
        for i, soft in enumerate(z.soft):
            ranks, _ = ranks_at_cuts(soft, np.array([z.truth, z.initial, z.stock]))
            print('pass', i, 'truth, initial, stock at native cut (25 means outside)',
                  ranks[:, 0], 'cuts admitting', (ranks <= 24).sum(1), flush=True)


if __name__ == '__main__':
    for p in sorted(root.glob('*.*.3'), key=lambda p: (-int(p.name.split('.')[0]), p.name)):
        inspect(*map(int, p.name.split('.')[:2]))
