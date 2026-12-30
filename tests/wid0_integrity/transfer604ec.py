# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed neighbor scorer on two disjoint non-recovery subsets."""
from collections import Counter
from neighbor604eb import Path, sys, check, roster
from consensus604dv import roster as selected


def classify(before, after, same, present):
    if before:
        assert present and after == same
        return 'retained' if same else 'loss'
    assert not after or (present and not same)
    if after:
        return 'repair'
    return ('ranking' if present else 'absent') + (' same' if same else ' changed')


def report(root, d):
    for prefix, rows, expected in [('dw', selected(root), 34), ('dy', roster(root), 41)]:
        counts = Counter()
        for _, record in rows:
            omit = None
            if prefix == 'dw':
                seed = record[0][0]
                change, = d.glob(f'dv-{seed}-*.npz')
                omit = int(change.stem.split('-')[-1])
            out = check(d, record, prefix, omit)
            counts.update(classify(*row) for row in out)
        assert counts.total() == expected
        print(prefix, counts, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
