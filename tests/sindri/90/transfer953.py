"""Check 952 direction and coverage on seven additional pairings."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from winner952 import build, follow, read, replay


def cases(factors, clock, fresh):
    for seed in (9240101, 9400101, 9400102):
        old = seed == 9240101
        truth, base = read(fresh if old else factors, f"{seed}-{'noise' if old else 'base'}")
        for label in (('delay', 'clock', 'joint') if old else ('clock', 'joint')):
            ref, src = read(clock, f'{seed}-noise') if label == 'joint' else read(factors, f'{seed}-{label}')
            assert ref == truth
            yield seed, label, truth, base, src


def assess(exe, truth, src, dst):
    rows, bits, steps, sites = follow(src, dst)
    errors = replay(exe, truth, rows)
    assert errors == [sorted(i ^ 7 for i, x in enumerate(word) if x != truth[i]) for word in bits]
    assert all(1260 <= i < 1440 for i in sites)
    print(len(steps), len(sites), list(map(len, errors)), bits[-1] == bits[0])
    return sites, bits[-1] == bits[0]


def run(exe, *folders):
    for seed, label, truth, base, src in cases(*folders):
        print(seed, label)
        a, b = replay(exe, truth, [base, src])
        f, forward = assess(exe, truth, src, base)
        r, reverse = assess(exe, truth, base, src)
        if not (forward and reverse):
            status = 'incomplete'
        elif a == b:
            assert not f and not r
            status = 'same'
        elif len(f) == len(r) or len(a) == len(b):
            status = 'tie'
        else:
            status = 'better' if (len(f) < len(r)) == (len(b) < len(a)) else 'worse'
        print(status, len(f & r), len(f | r))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(build(Path(sys.argv[1]).resolve(), Path(tmp)), *map(Path, sys.argv[2:]))
