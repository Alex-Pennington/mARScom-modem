# SPDX-License-Identifier: GPL-3.0-or-later
"""Locate 604cb damage while retaining rejected and partial blocks separately."""
from replica604cb import Path, sys, SEEDS, cases, replay, prefix
from shared604ad import word


def trace(t, native, arm, log):
    _, _, eom, pos, blocks, out = native
    if eom:
        assert pos == len(out)*4 == len(t)*4
    else:
        assert pos == -1 and len(out)*4 == blocks*40
    quality = [x.split() for x in log if x.startswith(f'Blockby {arm} ')]
    rows = [x.split() for x in log if x.startswith(f'Wordby {arm} ')]
    assert blocks <= len(rows) <= len(quality) <= len(rows)+1
    total = 0
    for j, q in enumerate(quality):
        assert int(q[3])+int(q[4]) == j
        if j >= len(rows):
            assert int(q[7]) and (not int(q[3]) or int(q[4]))
            print(j, 'stopped before decoding', q[5])
            continue
        assert rows[j][2] == q[3]
        stage = [int(x) for x in rows[j][3:]]
        assert len(stage) == 3
        ref, mask = word(t, j)
        if not mask:
            continue
        err = [((v^ref)&mask).bit_count() for v in stage]
        released = j < blocks
        if released:
            actual, observed = word(out, j)
            assert mask == observed and actual == (stage[-1] & mask)
            total += err[-1]
        if any(err) or not released or int(q[4]) or int(q[7]):
            state = 'released' if released else 'unreleased'
            if int(q[7]) and stage[0] != stage[-1]:
                assert not released
                state = 'weak disagreement'
            print(j, state, mask.bit_count(), q[5], 'alt', q[8], 'pending', q[4], err,
                  'refined-to-final', ((stage[1]^stage[2]) & mask).bit_count())
    assert total == prefix(t, out)[1]
    return total


def report(d):
    for seed in (30126424, 30126422):
        row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
        row[0], row[1] = seed, -3
        order = row[-1]
        for mask in (0, 2):
            row[-1] = order+10*mask
            baseline, _ = replay(d, d/'replica604cb', row)
            observed, log = replay(d, d/'block604ca', row)
            assert observed == baseline
            _, t, arms = observed
            for arm, native in enumerate(arms):
                print(seed, mask, arm, native[:5], flush=True)
                n = trace(t, native, arm, log)
                assert n == (16 if seed == 30126424 and mask == 0 else 0)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
