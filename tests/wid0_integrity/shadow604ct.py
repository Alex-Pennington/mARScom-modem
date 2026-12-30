# SPDX-License-Identifier: GPL-3.0-or-later
"""604cs held-out wrong delivery. Score a reference only after native selection."""
from fresh604cs import panel
from parent604cn import audit, build, probe, np, search, Path, sys


def check(z):
    t, w = int(z['target']), int(z['winner'])
    pool = z['pool'].tolist()
    q = dict(zip(z['ids'].tolist(), z['scores'].max(axis=1).tolist(), strict=True))
    assert (t^w).bit_count() == 23
    assert [min((t^v).bit_count() for v in pool[:n]) for n in (64, len(pool))] == [11, 7]
    _, old, best = search(pool, q)
    assert t not in old and w == best
    _, new, changed = search(pool+[t], q)
    return (sum(q[v] > q[t] for v in old), sum(q[v] > q[t] for v in new-old),
            changed == t, changed == w, changed in old)


def report(d):
    row, = [r for r in panel() if r[:2] == (32126442, -4)]
    exe = d/'shadow604ct'
    build(exe, probe)
    audit(d, exe, row[0], {1: 23}, row=row)
    for a in (0, 1):
        with np.load(d/f'cn-{row[0]}-{a}-1.npz') as z:
            print('stronger old / added, exact, unchanged, original member', a, check(z))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
