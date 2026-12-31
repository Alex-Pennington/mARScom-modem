# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate the two local 1102l stdout logs against the recorded outcomes."""
from ast import literal_eval
from pathlib import Path
import sys


def expected():
    grid = {}
    for (mode, mult), size in zip([('150S', 5), ('150S', 6), ('300S', 5), ('300S', 6)],
                                  [1848, 2244, 3520, 4312], strict=True):
        for restored in (False, True):
            grid[mode, mult, restored, 0] = ('content ok', size, True, None)
            grid[mode, mult, restored, 1] = ('content wrong', 0, False, None)
    for mode, size in [('600S', 225), ('600L', 1800)]:
        grid[mode, False] = ('content ok', size, True, 'real')
        grid[mode, True] = ('content wrong', 0, False, 'NOT REAL')
    for n in (25, 26, 32, 33):
        for restored in (False, True):
            for wrong in (False, True):
                grid[n, restored, wrong] = ('content not verifiable', 45*(n-1)-1, False, 'NOT VERIFIABLE')
    return grid


def verify(lines):
    remaining = expected()
    for line in lines:
        left, right = line.strip().split(') (', 1)
        key = literal_eval(left+')')
        verdict, credit, real, last = literal_eval('('+right)
        if type(credit) is not int or type(real) is not bool or key not in remaining:
            raise ValueError(('bad row or duplicate', key))
        if (verdict, credit, real, last.split(':', 1)[0] if last else last) != remaining.pop(key):
            raise ValueError(('changed receipt', key))
    if remaining:
        raise ValueError(('missing', list(remaining)))
    return len(expected())


if __name__ == '__main__':
    print(verify(line for name in sys.argv[1:] for line in Path(name).read_text().splitlines()))
