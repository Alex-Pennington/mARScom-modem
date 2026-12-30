# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate a symbol's contribution as an observation and as a gain reference."""
from damage604bw import Path, sys, np, digits, coherent, TARGETS, select


def influence(c, u, labels, stock, rival):
    i = np.arange(40)
    a, b = digits(np.stack((stock, rival)))
    table = coherent(c, u, labels)
    scale = np.ptp(table, axis=1).sum()
    z = c[i, :, labels]
    delta = (c[i, :, b] - c[i, :, a])*u
    weight = np.maximum(0, 9-abs(i[:, None]-i))
    np.fill_diagonal(weight, 0)
    den = weight.sum(1)
    pair = (delta @ z.conj().T).real * weight
    rows = pair.sum(1)/den
    np.testing.assert_allclose(rows, table[i, b]-table[i, a], atol=1e-10)
    # Column j removes only neighbor j from every gain, preserving all targets.
    no_train = (pair.sum(1)[:, None]-pair)/(den[:, None]-weight)
    np.testing.assert_allclose(no_train.diagonal(), rows, atol=1e-10)
    return np.stack((rows.sum()-rows, no_train.sum(0), no_train.sum(0)-rows))/scale


def report(folder):
    for seed, j in TARGETS.items():
        with np.load(folder/f'{seed}.npz', allow_pickle=False) as z:
            c, u, words, t = [z[k] for k in ('corr', 'used', 'words', 'target')]
        labels = digits(words[0:1])[0]
        stock = words[-1]
        rival, _ = select(c, u, labels)
        margins = influence(c, u, labels, stock, rival)
        assert np.isfinite(margins).all() and np.min(abs(margins)) > 1e-10
        print(seed, j, 'errors', int((rival != t).sum()), 'minima %',
              (100*margins.min(1)).round(5).tolist(),
              'flips', [np.flatnonzero(row < 0).tolist() for row in margins])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
