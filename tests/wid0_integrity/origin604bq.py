# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate shared training, list coverage and post-search consensus."""
from fresh604bq import Path, sys, np, lists, fitted, best, agreed, ascend
from phase604bf import digits, direct


def analyze(f, w):
    with np.load(f, allow_pickle=False) as record:
        c, u, labels, soft, t, old = [record[k] for k in ('c','u','labels','soft','t','old')]
    a, b = lists(c, u, labels, soft)
    x, sx = ascend(c, w, a)
    y, sy = ascend(c, w, b)
    assert sx == sy == 'stop'
    refined = best(soft)
    equal = np.array_equal(labels, digits(refined[None])[0])
    if equal:
        np.testing.assert_array_equal(a, b)
    shared = len(a)+len(b)-len(np.unique(np.vstack((a,b)),axis=0))
    assert np.array_equal(old, t)
    ref = direct(c, t)
    print(f.stem, int(equal), shared, int((refined != t).sum()),
          *[int((pool != t).sum(1).min()) for pool in (a,b)], len(x)-1, len(y)-1,
          int(agreed(x[0],y[0])), int(agreed(x[-1],y[-1])),
          *[round(float((direct(c, v)-ref)@w/ref[:15].mean()), 7) for v in (x[0], x[-1])],
          flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[1])
    _, w = fitted(Path(sys.argv[2]))
    files = sorted(d.glob('3012641*_*.npz'))
    assert len(files) == 22
    for f in files:
        analyze(f, w)
