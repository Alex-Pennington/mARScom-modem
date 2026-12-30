# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate neighbor prediction by offset on the two fixed 4803416 lists."""
from neighbor604eb import np, Path, sys, digits, predict


def products(z):
    n = z.shape[1]
    prediction = np.zeros_like(z)
    weight = np.zeros(n)
    for k in range(1, min(n, 9)):
        w = 9-k
        prediction[:, k:] += w*z[:, :-k]
        prediction[:, :-k] += w*z[:, k:]
        weight[k:] += w
        weight[:-k] += w
    assert (weight > 0).all()
    return (z*prediction.conj()).real / weight[None, :, None]


def read(d, j):
    with np.load(d/f'ed-4803416-{j}.npz') as z:
        words, values, t = z['words'], z['values'], int(z['target'])
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        c, used = z['corr'], z['used']
        assert t == int(z['target'])
    assert used.shape == (40, 15)
    active = np.flatnonzero(used.any(0))
    wrong = words[words != t]
    labels = digits((np.r_[wrong, t][:,None] >> np.arange(40)) & 1)
    samples = c[:, active, :].transpose(0,2,1)[np.arange(40), labels]
    cell = products(samples)
    total = cell.sum(axis=(1,2))
    np.testing.assert_allclose(total[:-1], values[words != t], atol=1e-9, rtol=1e-12)
    np.testing.assert_allclose(total[-1], predict(c, used, labels[-1:])[0],
                               atol=1e-9, rtol=1e-12)
    return active-7, wrong, cell, t, samples


def compare(gaps):
    assert len(gaps) and np.isfinite(gaps).all()
    return (1+int((gaps > 1e-9).sum()), int((abs(gaps) <= 1e-9).sum()),
            float(-gaps.max()))


def report(d):
    for j in (2, 6):
        offsets, words, cell, target, _ = read(d, j)
        parts = cell.sum(1)
        g = parts[:-1]-parts[-1]
        print('block', j, offsets, 'original', compare(g.sum(1)))
        for omit in range(-7, 8):
            keep = offsets != omit
            if keep.any() and not keep.all():
                print('omit', omit, compare(g[:,keep].sum(1)))
        dom = (g > 1e-9).all(1)
        print('strictly better on all', dom.sum())
        if dom.any():
            i = g.min(1).argmax()
            print('strongest minimum', g[i].tolist(), (int(words[i])^target).bit_count())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
