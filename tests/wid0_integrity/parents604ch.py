# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound every possible top-eight expansion in the blend interval on the control."""
from blend604ch import Path, sys, np, TemporaryDirectory, chdir, explained, case, replay, pack
from dynamic604cg import patch, kit, build
from pooling604cf import instrument
from alignment604cd import expand

# Rounded down from 604ch to enlarge the interval under test.
LOW = .85697
K = 32


def observe(f):
    instrument(f)
    patch(f)
    kit.replace(f, '    constexpr int shortlist = 8;', f'    constexpr int shortlist = {K};')


def certify(old, new, low, k, size=8):
    # Ordered by the mean score at weight 1. Bound the best excluded
    # score above, and the eighth included score below, on each slab.
    assert size <= k < len(old)
    gaps = []
    for l, h in zip(np.linspace(low, 1., 65)[:-1], np.linspace(low, 1., 65)[1:]):
        a = (1-l)*old+l*new
        b = (1-h)*old+h*new
        lower = np.minimum(a[:k], b[:k]).max(1)
        upper = np.maximum(a[k:], b[k:]).max()
        gaps.append(np.sort(lower)[-size]-upper)
    return min(gaps)


def report(d):
    exe = d/'parents604ch'
    build(exe, observe)
    with TemporaryDirectory() as tmp, chdir(tmp):
        obs, log = replay(d, exe, case(29126417))
        stats = np.fromfile('moments.bin', dtype=np.float64).reshape(-1, 26, 16)
    _, t, arms = obs
    ref = pack(t, 0)
    rows = [s.split() for s in log if s.startswith('Align604 ')]
    assert len(rows) == len(stats)
    for arm in ('0', '1'):
        p = next(s.split()[2] for s in log if s.startswith(f'Trace {arm} '))
        e, = [s.split() for s in log if s.startswith(f'Energy604 {arm} {p} ')]
        assert list(map(int, e[3:6])) == [-10, 96, 2496]
        energy = np.array(list(map(float.fromhex, e[6:]))).reshape(26, 3).sum(0)
        ix = [i for i, row in enumerate(rows) if row[1:3] == [arm, p]]
        visits = [int(rows[i][3]) for i in ix]
        pool, = [list(map(int, s.split()[5:])) for s in log if s.startswith(f'Ranked {arm} {p} ')]
        assert len(pool) == len(set(pool)) == 1537
        assert visits[1537:] == list(expand(pool[:K]))
        x = stats[ix]
        old = explained(x).sum(1)/energy
        new = (explained(x[:, [0, -1]]).sum(1)+explained(x[:, :-1]+x[:, 1:]).sum(1))/(2*energy)
        np.testing.assert_allclose(new, [list(map(float.fromhex, rows[i][4:])) for i in ix],
                                   atol=1e-12, rtol=0)
        order = [visits.index(w) for w in pool]
        assert sorted(range(1537), key=lambda i: (new[i].max(), visits[i]), reverse=True) == order
        gap = certify(old[order], new[order], LOW, K)
        print('arm', arm, 'parent exclusion gap', gap, flush=True)
        assert gap > 1e-12
        # A strict single timing line belonging to an initial word need
        # only beat every other word at both ends, by linearity.
        ids, indices = np.unique(visits, return_index=True)
        winner = visits.index(pool[0])
        offset = new[winner].argmax()
        assert (pool[0]^ref).bit_count() == 26
        other = indices[ids != pool[0]]
        for alpha in (LOW, 1.):
            s = (1-alpha)*old+alpha*new
            margin = s[winner, offset]-s[other].max()
            print('weight', alpha, 'distinct', len(ids), 'offset', offset-1, 'margin', margin, flush=True)
            assert margin > 1e-12


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
