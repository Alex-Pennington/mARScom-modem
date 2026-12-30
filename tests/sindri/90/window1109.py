# SPDX-License-Identifier: GPL-3.0-or-later
"""Single erasures at steps 686 through 691 on the 1108 contrasts."""
from competitor1101 import Path, sys, inputs, forced
from collateral1108 import releases, change


def erase(v, k):
    x = v.copy()
    if k is not None:
        x[k] = 0
    return x


def gap(v, truth):
    c = list(forced(v[:1384], 655))[-1]
    b = (truth >> 655) & 1
    return c[1-b]-c[b]


def compare(folder):
    rows = list(inputs(folder))
    assert [(s, i) for s, i, _, _ in rows] == [
        (s, i) for s in (9680101, 9680102) for i in (None, 1306, 1339, 1349)]
    previous = {}
    for k in (None, *range(1372, 1384)):
        gaps = [gap(erase(v, k), t) for _, _, v, t in rows]
        print(k, gaps, 'ties', gaps.count(0), flush=True)
        if k in (None, 1383) or min(gaps[1:4]) <= 0:
            continue  # 1108 already inspected the full 1383 release.
        for j, (seed, site, v, t) in enumerate(rows):
            if j not in previous:
                previous[j] = releases(v)
            after = releases(erase(v, k))
            diff = [change(a, b, t) for a, b in zip(previous[j], after, strict=True)]
            assert not gaps[j] or (gaps[j] > 0) == (((after[1] ^ t) >> 655) & 1 == 0)
            print('all', k, seed, site, diff, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    compare(Path(sys.argv[1]))
