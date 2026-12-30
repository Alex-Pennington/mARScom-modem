# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit the four-list union and a separate reference score on a paired failure."""
from neighbor604eb import np, Path, sys, predict, encoded, digits, union, listing, rescore, scaled
from diversity604ea import grade


def merge(groups, stock):
    return np.unique(np.concatenate([*groups, [stock]]))


def scores(c, u, words):
    labels = digits((words[:,None] >> np.arange(40)) & 1)
    return predict(c, u, labels)


def check(d, seed, j):
    with np.load(d/f'dy-{seed}-{j}.npz') as z:
        c, u, initial = z['corr'], z['used'], z['first']
        stock, target = int(z['winner']), int(z['target'])
    groups = [listing(scaled(rescore(c, mask, labels)))[0]
              for mask in (u, union(u)) for labels in (initial, encoded(stock))]
    assert groups[0][0] == stock
    pool = merge(groups, stock)
    values = scores(c, u, pool)
    assert np.isfinite(values).all()
    ranking = np.lexsort((-pool, -values))
    leader = int(pool[ranking[0]])
    with np.load(d/f'eb-{seed}-{j}.npz') as base:
        np.testing.assert_array_equal(merge(groups[-1:], stock), base['words'])
        np.testing.assert_allclose(values[np.searchsorted(pool, base['words'])],
                                   base['scores'], atol=1e-10, rtol=1e-12)
    # No reference in either the merge or ranking.
    ref = scores(c, u, np.array([target]))[0]
    if target in pool:
        np.testing.assert_allclose(values[np.searchsorted(pool,target)], ref,
                                   rtol=1e-12, atol=1e-10)
    print(seed, j, [grade(g.tolist(),target) for g in groups])
    print('size, errors/min/rank, above, leader minus target', len(pool),
          grade(pool[ranking].tolist(),target), int((values > ref+1e-10).sum()),
          float(values.max()-ref))
    np.savez(d/f'ed-{seed}-{j}.npz', groups=groups, words=pool, values=values,
             target=target, winner=leader, stock=stock)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for block in (2, 6):
        check(Path(sys.argv[1]).resolve(), 4803416, block)
