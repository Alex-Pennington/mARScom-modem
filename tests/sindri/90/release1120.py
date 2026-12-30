# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect whole releases after removing 1401, including terminal decisions."""
from window1109 import Path, sys, inputs, erase, releases, change


def report(folder):
    for s, site, v, t in inputs(folder):
        before, after = releases(v), releases(erase(v, 1401))
        diffs = [change(a, b, t) for a, b in zip(before, after, strict=True)]
        print(s, site, *[(fixed, lost, len(shared)) for fixed, lost, shared in diffs], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
