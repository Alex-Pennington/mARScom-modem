# SPDX-License-Identifier: GPL-3.0-or-later
"""Use preceding recovery delay as a second test on stored word comparisons."""
from blind604di import np, GRID, choose, Path, sys, pack
from fourth604dj import cells, roster
from short604dk import select


# Frozen full changed calls from the two observer reports, for input validation only.
EXPECTED = {4806038: (2,), 4801220: (3,), 4802202: (0,), 4903913: (2,),
            4909281: (0,), 4907695: (3, 4), 4801299: (2,), 4803986: (10,),
            4807680: (1,), 4906657: (6, 8), 4904919: (9,)}


def prior_check(q, previous):
    (_, peak), gap = choose(q)
    support = None
    if previous is not None:
        idx = abs(GRID) == abs(previous)
        assert idx.sum() == 2
        before, after = q[idx].max(axis=0)
        support = float(after-before)
    take = gap < -1e-10 and (support is None or support < -1e-10)
    return peak, gap, support, take


def report(root, d):
    groups = list(cells(root))
    records = roster(root)+select(groups)
    assert {r[0][0] for _, r in records} == set(EXPECTED) and len(records) == 11
    count = 0
    for _, (t, truth, records_by_arm) in records:
        stock = records_by_arm[0]
        seed = t[0]
        prev = None
        total = (int(stock[-1], 16)^int(truth, 16)).bit_count()
        outside = total
        blind = guarded = total
        for j in EXPECTED[seed]:
            path = d/f'dj-{seed}-{j}.npz'
            with np.load(path) as z:
                initial, winner, target = map(int, (z['initial'], z['winner'], z['target']))
                assert initial != winner and winner == pack(stock[-1], j)
                assert target == pack(truth, j)
                peak, gap, support, take = prior_check(z['scores'], prev)
            old = (winner^target).bit_count()
            diff = (initial^target).bit_count()-old
            outside -= old
            if gap < -1e-10:
                blind += diff
            if take:
                guarded += diff
            if prev is not None or take:
                print(seed, j, prev, peak, round(gap, 9),
                      None if support is None else round(support, 9), take)
            prev = peak
            count += 1
        assert outside >= 0
        print(seed, 'stock/blind/guarded/other', total, blind, guarded, outside)
    assert count == 13


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
