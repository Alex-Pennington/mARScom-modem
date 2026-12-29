"""Native paired cubic interpolation with independent checks of the 738 baselines."""
import inspect
from pathlib import Path
import sys

import check738
import replay738 as driver


def interpolate(a, b, d, e):
    # Lagrange interpolation at -1, 0, 1 from nodes -3, -2, 2, 3.
    return ((-2*a+6*b+2*d-e)/5, (-4*a+9*b+9*d-4*e)/10,
            (-a+2*b+6*d-2*e)/5)


def cubic(obs, center):
    x = repair(obs, center)
    y = interpolate(*(x[center+k] for k in (-3, -2, 2, 3)))
    for i, v in enumerate(y, center-1):
        x[i] = clamp(v)
    return x


def check():
    for power in range(4):
        got = interpolate(*(k**power for k in (-3, -2, 2, 3)))
        assert got == tuple(k**power for k in (-1, 0, 1))


COMPARE = """
        assert baseline[key] == [after-center,len(raw),len(actual),len(truth),
                                 len(actual-raw),len(truth-raw),len(actual-truth),len(truth-actual),
                                 c0,c1,c2]
        trial, c3 = decode(cubic(xobs, after))
        oracle, c4 = (trial,c3) if after == center else decode(cubic(xobs, center))
        group = 'prior' if diagnosis else ('miss' if after != center else 'control')
        for name, one, three, clean in [('estimated',actual,trial,c3), ('known',truth,oracle,c4)]:
            print('result',group,*key,name,len(one),len(three),len(three-raw),
                  len(three-one),len(one-three),clean,flush=True)
"""


def run(repo, job, timing, saved):
    check()
    check738.check(timing, saved)
    old = {}
    for line in saved.read_text().splitlines():
        if line.startswith('73'):
            seed, arm, rms, *values = line.split()
            old[int(seed), arm, int(rms)] = list(map(int, values))
    driver.HELPER += 'baseline='+repr(old)+'\n'+inspect.getsource(interpolate)+inspect.getsource(cubic)
    prefix, mark, _ = driver.REPLAY.partition('        print(*key,')
    assert mark
    driver.REPLAY = prefix+COMPARE
    driver.run(repo, job, timing)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
