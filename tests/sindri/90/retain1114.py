# SPDX-License-Identifier: GPL-3.0-or-later
"""Retain observation 1380 and compare both constrained winners across sites."""
from delay1113 import Path, sys, inputs, STEPS, compare


def contrasts(rows):
    base = {}
    for seed, site, v, truth in rows:
        assert v[1380] != 0
        for i in (655, 659, 660, 661):
            gaps, paths = compare(v[:1404], i, truth)
            if site is None:
                base[seed, i] = gaps, paths
            ref, old = base[seed, i]
            delta = [g-gaps[0] for g in gaps]
            residual = [d-r+ref[0] for d, r in zip(delta, ref)]
            unclear = [j for j, a, b in zip(STEPS, paths, old)
                       if a != b or any(n != 1 for n, _ in a)]
            yield seed, site, i, gaps, delta, residual, unclear


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for row in contrasts(inputs(Path(sys.argv[1]))):
        print(*row, flush=True)
