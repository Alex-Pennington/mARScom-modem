# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate training diversity, mask diversity and closed-path availability."""
from radius604dz import np, Path, sys, roster, FRESH, pack
from reach604dq import listing, union, rescore
from list514 import digits


def encoded(w):
    return digits(((w >> np.arange(40)) & 1)[None])[0]


def grade(words, target):
    return ((words[0]^target).bit_count(), min((w^target).bit_count() for w in words),
            words.index(target)+1 if target in words else None)


def inspect(d, record):
    t, truth, arms = record
    seed = t[0]
    rows = []
    for j in range(len(truth)//10):
        with np.load(d/f'dy-{seed}-{j}.npz') as z:
            corr, used, first = z['corr'], z['used'], z['first']
            initial, stock, target = (int(z[k]) for k in ('initial','winner','target'))
            assert stock == int(z['refined'])
            assert stock == pack(arms[0][-1],j) and target == pack(truth,j)
            np.testing.assert_array_equal(encoded(initial), first)
            np.testing.assert_array_equal(rescore(corr, used, first), z['soft'])
        pooled, refined = union(used), encoded(stock)
        assert (pooled >= used).all()
        changed = int((first != refined).sum())
        extra = int((used != pooled).sum())
        rows.append((extra, changed, target != stock))
        if target == stock:
            continue
        print(seed, j, 'slots', used.sum(), pooled.sum(), 'labels', changed, flush=True)
        pools, soft = [], []
        for mask in (used, pooled):
            for labels in (first, refined):
                s = rescore(corr, mask, labels)
                q = listing(s)[0].tolist()
                soft.append(s)
                pools.append(q)
        assert pools[0][0] == stock
        print('distinct soft/lists', len({x.tobytes() for x in soft}),
              len(set(map(tuple,pools))), 'grades', [grade(q,target) for q in pools],
              flush=True)
        oracle = [grade(listing(rescore(corr, mask, encoded(target)))[0].tolist(), target)
                  for mask in (used, pooled)]
        print('reference training', oracle, flush=True)
        np.savez(d/f'ea-{seed}-{j}.npz', pools=pools, soft=soft, target=target, winner=stock)
    return rows


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    rows = [r for _, record in roster(root, (-1,), FRESH) for r in inspect(d, record)]
    assert len(rows) == 28
    for wrong in (False, True):
        group = [(x,y) for x,y,w in rows if w == wrong]
        print('wrong',wrong,'n',len(group),'different mask, labels, both',
              sum(x>0 for x,y in group), sum(y>0 for x,y in group),
              sum(x>0 and y>0 for x,y in group))
