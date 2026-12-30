# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply the frozen 604ej witness to already generated word lists."""
from collections import Counter
from lagbound604ej import Path, sys, np, digits, gaps, parts
from radius604dz import FRESH
from silent604dy import SEEDS

DW = (4806972, 4801523, 4903903, 4802507, 4805598)
WEIGHTS = np.zeros((8, 2))
WEIGHTS[[1, 3, 6], 0] = 1.56705050, 5.47482095, 6.29013955
WEIGHTS[:2, 1] = 1.61077437, 1.05721463


def eligible(u):
    return tuple(np.flatnonzero(u.any(0))) in ((5, 7), (6, 7))


def roster(d):
    for key, prefix, seeds, size in [('eb', 'dy', FRESH, 28), ('dw', 'dw', DW, 34),
                                     ('dy', 'dy', SEEDS, 41)]:
        names = [p for seed in seeds for p in sorted(d.glob(f'{prefix}-{seed}-*.npz'))]
        assert len(names) == size
        for p in names:
            _, seed, j = p.stem.split('-')
            if seed != '4803416':
                yield key, int(seed), int(j), p


def assess(d, seed, j, p):
    with np.load(p) as z:
        u = z['used']
        if not eligible(u):
            return None
        c = z['corr']
        stock, t = int(z['winner']), int(z['target'])
    with np.load(d/f'eb-{seed}-{j}.npz') as z:
        words, baseline = z['words'], z['scores']
        assert int(z['stock']) == stock and int(z['target']) == t
    labels = digits((words[:, None] >> np.arange(40)) & 1)
    data = c[:, u.any(0), :].transpose(0, 2, 1)[np.arange(40), labels]
    a = parts(data)
    np.testing.assert_allclose(a.sum((1, 2)), baseline, atol=1e-9, rtol=1e-12)
    assert t in words and words[baseline.argmax()] == t
    score = (a*WEIGHTS).sum((1, 2))
    assert np.isfinite(score).all()
    margin = score[words == t].item() - score[words != t].max()
    print(seed, j, np.flatnonzero(u.any(0))-7, (stock^t).bit_count(), float(margin))
    if margin <= 1e-9:
        print('failure', seed, j, 'stock errors', (stock^t).bit_count(),
              'leader errors', (int(words[score.argmax()])^t).bit_count(),
              'rank', 1+int((score > score[words == t]+1e-9).sum()), 'margin', margin)
    return stock == t, margin > 1e-9


def report(d):
    for j in (2, 6):
        g, _ = gaps(d, j)
        adv = (g*WEIGHTS).sum((1, 2)).max()
        print('discovery', j, -adv)
        assert adv < -1e-9
    rows, seen = Counter(), set()
    for key, seed, j, p in roster(d):
        assert (seed, j) not in seen and seed != 4803416
        seen.add((seed, j))
        rows[key, assess(d, seed, j, p)] += 1
    assert len(seen) == 94
    print(rows)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
