# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate delay scoring from the attainable payload with two fixed alternatives."""
from prior604dm import prior_check, Path, sys, pack, np, GRID
from coupled604dn import roster
from fourth604dj import audit


CASES = {4807680: ((1,), 0), 4906657: ((6, 8), 51),
         4808480: ((0, 1), 18), 4902755: ((3, 4), 17)}


def known_spacing(q):
    assert q.shape == (len(GRID), 2) and np.isfinite(q).all()
    a, b = q[abs(GRID) == 5].max(axis=0)
    return float(b-a)


def report(d, record):
    t, truth, arms = record
    assert t[4] == .5
    seed = t[0]
    blocks, expected = CASES[seed]
    stock = arms[0][-1]
    total = (int(stock, 16)^int(truth, 16)).bit_count()
    outside = prior = spaced = oracle = total
    previous = None
    for j in blocks:
        with np.load(d/f'dj-{seed}-{j}.npz') as z:
            incoming, winner, target = map(int, (z['initial'], z['winner'], z['target']))
            assert target == pack(truth, j) and winner == pack(stock, j)
            previous, _, _, take = prior_check(z['scores'], previous)
            gap = known_spacing(z['scores'])
        a, b = (incoming^target).bit_count(), (winner^target).bit_count()
        outside -= b
        prior += (a-b) if take else 0
        spaced += (a-b) if gap < -1e-10 else 0
        oracle += min(0, a-b)
        print(seed, j, a, b, take, round(gap, 9))
    assert outside == 0 and prior == expected
    print(seed, 'stock/prior/known/minimum', total, prior, spaced, oracle, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    for order, record in roster(root)[:4]:
        if record[0][0] not in (4807680, 4906657):
            audit(d, order, record)
        report(d, record)
