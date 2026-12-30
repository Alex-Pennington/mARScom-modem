# SPDX-License-Identifier: GPL-3.0-or-later
"""Test union disagreement outside the native recovery calls."""
from second604aq import Path, sys, np, best, compare, digits
from consensus604dv import roster, pack


def warnings(a, b, stock):
    return a != stock or b != stock, a != stock and b != stock


def word(bits):
    return int(bits @ (1 << np.arange(40)))


def cases(root, d):
    for _, (t, truth, arms) in roster(root):
        seed = t[0]
        with np.load(next(d.glob(f'dv-{seed}-*.npz'))) as r:
            assert int(r['winner']) != int(r['initial'])
        changed, = d.glob(f'dv-{seed}-*.npz')
        j0 = int(changed.stem.split('-')[-1])
        for j in range(len(truth)//10):
            if j == j0:
                continue
            with np.load(d/f'dw-{seed}-{j}.npz') as z:
                old, new, stock = [int(z[x]) for x in ('initial', 'refined', 'winner')]
                assert new == stock == pack(arms[0][-1], j)
                assert word(best(z['soft'])) == new
                bits = (old >> np.arange(40)) & 1
                np.testing.assert_array_equal(digits(bits[None])[0], z['first'])
                a, b, delta = compare(z['corr'], z['used'], z['first'], z['soft'])
                x, y = word(a), word(b)
                flags = warnings(x, y, stock)
                target = int(z['target'])
                assert target == pack(truth, j)
                yield seed, j, delta, [(v^target).bit_count() for v in
                                       (old, stock, x, y)], (x^y).bit_count(), flags


def report(root, d):
    rows = list(cases(root, d))
    assert len(rows) == 34 and sum(r[3][1] != 0 for r in rows) == 1
    for row in rows:
        if any(row[3]) or any(row[-1]):
            print(row)
    for k in (0, 1):
        print('either' if k == 0 else 'both',
              [sum(r[-1][k] for r in rows if bool(r[3][1]) == wrong)
               for wrong in (True, False)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
