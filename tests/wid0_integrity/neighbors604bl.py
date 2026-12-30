# SPDX-License-Identifier: GPL-3.0-or-later
"""All one-symbol alternatives on a full-rank 20-symbol projection."""
from visible604bl import np, Path, sys, generator, rank, windows, cached, digits
from split604bj import masked


def value(c, w, labels):
    z = c[np.arange(40), :, labels]
    q = np.sum(np.abs(z)**2, axis=0)@w[:15]
    for k in range(1, 9):
        q += (9-k)/36*((z[k:]*z[:-k].conj()).real.sum(0)@w[15:])
    return q


def gains(c, w, labels, keep):
    # At one position all terms not incident to it cancel.
    z = masked(c, keep)
    selected = z[np.arange(40), :, labels]
    near = np.zeros_like(selected)
    for k in range(1, 9):
        near[k:] += (9-k)*selected[:-k]/36
        near[:-k] += (9-k)*selected[k:]/36
    score = (np.abs(z)**2*w[None, :15, None] +
             (z*near.conj()[:, :, None]).real*w[None, 15:, None]).sum(1)
    return score-score[np.arange(40), labels, None]


def report(folder):
    p = np.arange(40) % 2 == 0
    masks = np.vstack((windows(), p, ~p))
    g = generator()
    assert all(rank(g, m) == 40 for m in masks)
    for s, j, level, c, w, a, b, t in cached(folder):
        labels = digits(t[None])[0]
        counts, listed = [], []
        pool = digits(np.unique(np.vstack((a, b)), axis=0))
        for keep in masks:
            q = gains(c, w, labels, keep)
            assert np.all(q[~keep] == 0)
            i, d = np.unravel_index(q.argmax(), q.shape)
            test = labels.copy()
            test[i] = d
            z = masked(c, keep)
            delta = value(z, w, test)-value(z, w, labels)
            assert abs(delta-q.max()) < 1e-8
            assert np.count_nonzero(np.abs(q) > 1e-9) == 60
            counts.append(int((q > 0).sum()))
            near = ((pool != labels) & keep).sum(1) == 1
            listed.append(int(((q[np.arange(40), pool[near]].sum(1)) > 0).sum()))
        print(s, j, level, sum(x > 0 for x in counts[:40]), max(counts[:40]),
              counts[-2:], sum(x > 0 for x in listed[:40]), listed[-2:], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
