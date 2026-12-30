# SPDX-License-Identifier: GPL-3.0-or-later
"""Rerank the frozen list after deleting a position from both roles."""
from influence604bx import Path, sys, np, digits, coherent, TARGETS, influence
from list514 import paths
from pool604bt import choose


def remove(c, u, labels, j):
    table = np.zeros((40, 4))
    for i in range(40):
        if i == j:
            continue
        gain = np.zeros(c.shape[1], complex)
        den = 0
        for k in range(max(0, i-8), min(40, i+9)):
            if k == i or k == j:
                continue
            w = 9-abs(i-k)
            gain += w*c[k, :, labels[k]]
            den += w
        for f in np.flatnonzero(u[i]):
            table[i] += (c[i, f] * gain[f].conjugate()).real / den
    return table


def report(folder):
    for seed, block in TARGETS.items():
        with np.load(folder/f'{seed}.npz', allow_pickle=False) as z:
            c, u, words, t = [z[k] for k in ('corr', 'used', 'words', 'target')]
        labels = digits(words[0:1])[0]
        m = coherent(c, u, labels)
        scale = np.ptp(m, axis=1).sum()
        pool, d, _ = paths(m, width=24)
        stock = words[-1]
        orig = choose(m[np.arange(40), d].sum(1), np.ones(len(pool), bool))
        margins = influence(c, u, labels, stock, pool[orig])[2]
        stock_d = digits(stock[None])[0]
        exact, same = [], []
        for j in range(40):
            q = remove(c, u, labels, j)
            s = q[np.arange(40), d].sum(1)
            diff = (s[orig]-q[np.arange(40), stock_d].sum())/scale
            np.testing.assert_allclose(diff, margins[j], atol=1e-11)
            k = choose(s, np.ones(len(pool), bool))
            if k == orig:
                same.append(j)
            if np.array_equal(t, pool[k]):
                exact.append(j)
            if diff < 0:
                print('flip', seed, j, 'new errors', int((pool[k] != t).sum()),
                      'ahead', int((s > q[np.arange(40), stock_d].sum()+1e-10).sum()))
        print(seed, block, 'same', len(same), 'exact', exact, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
