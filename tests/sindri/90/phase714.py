"""Separate phase from magnitude and test blind center-phase omission."""
from pathlib import Path
import sys
import numpy as np
from window714 import cases, points, nearest, terms, tally, TARGETS, RADII


def split(y, p, radius):
    center, left, right = terms(y, p, radius)
    # y/center is the fitted center coefficient. Recover its phase alone.
    assert (abs(y) > 1e-10).all()
    h = y/center
    unit = h/abs(h)
    return center*abs(h), y/abs(h), (center+left+right)*unit


def audit(q, path):
    totals = np.zeros((3, 3, 5), dtype=int)
    for key, y, native, ref, n in cases(q, path):
        for k, radius in enumerate(RADII):
            phase, scale, both = split(y, q[native], radius)
            for row, z in zip(totals[k], [phase, scale, both], strict=True):
                row += tally(nearest(q, z), native, ref, n)
            if radius == 8 and key in TARGETS:
                for kind, labels in [('native', native), ('control', ref)]:
                    values = split(y, q[labels], radius)
                    for j in TARGETS[key]:
                        print(key[0], j, kind, ref[j], *nearest(q, np.array(values)[:, j]))
    print(path.name, totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for name in sys.argv[2:]:
        audit(points(Path(sys.argv[1])), Path(name))
