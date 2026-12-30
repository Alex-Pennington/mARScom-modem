# SPDX-License-Identifier: GPL-3.0-or-later
"""Check reachability and paired bit changes on the two contrasting full words."""
from stage604cc import Path, sys, SEEDS, cases, replay
from coverage604ae import check, distances, observe, build
from labels604ao import instrument, parse, count, rescore, digits, np, pack
from digit604bv import coherent, evaluate


def changes(ref, a, b):
    before, after = a ^ ref, b ^ ref
    return [(before & ~after).bit_count(), (after & ~before).bit_count(),
            (before & after).bit_count()]


def report(d):
    row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
    row[0], row[1] = 30126424, -3
    baseline, _ = replay(d, d/'baseline', row)
    def both(f):
        instrument(f)
        observe(f)
    exe = d/'reach604cc'
    build(exe, both)
    observed, log = replay(d, exe, row)
    assert baseline == observed
    _, t, arms = observed
    assert arms[0][-1] == arms[1][-1] and len(t) == 116
    for arm, native in enumerate(arms):
        check(t, native, arm, log)
        trace = [list(map(int,x.split()[2:])) for x in log if x.startswith(f'Trace {arm} ')]
        pools = {int(x.split()[2]):list(map(int,x.split()[5:]))
                 for x in log if x.startswith(f'Ranked {arm} ')}
        for j in (3, 8):
            pos, stop, first, mid, final = trace[j]
            assert not stop
            target = pack(t, j)
            bits = (target >> np.arange(40)) & 1
            c, u, teacher, soft = parse(log, arm, j)
            paths = [list(map(int,x.split()[2:])) for x in log
                     if x.startswith(f'Coherent {arm} ')][j]
            rank = count(bits, soft)
            assert (target in paths) == (rank <= 24)
            corrected = rescore(c, u, digits(bits[None])[0])
            print('stage', arm, j, changes(target, first, mid), changes(target, mid, final),
                  changes(target, first, final), 'search', distances(target, pools[pos])
                  if pos in pools else None, 'ranks', rank, count(bits, corrected),
                  'digit', evaluate(coherent(c, u, teacher), soft, bits)[:4], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
