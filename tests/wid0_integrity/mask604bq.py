# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare native and center candidate coverage on the four missed words."""
from fresh604bq import Path, sys, np, rescore, best, paths, fitted, ascend, lists
from phase604bf import direct, digits


def report(d, source):
    _, w = fitted(source)
    for level in (-3, 8):
        for j in (4, 6):
            with np.load(d/f'30126412_{level}_{j}.npz', allow_pickle=False) as x:
                c, u, labels, soft, t = [x[k] for k in ('c','u','labels','soft','t')]
            a, b = lists(c, u, labels, soft)
            np.testing.assert_array_equal(a, b)
            x, y = soft.reshape(40,2).T/2
            native, _, q = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
            np.testing.assert_array_equal(native[q.argmax()], best(soft))
            assert np.array_equal(best(soft), t) and np.array_equal(digits(t[None])[0], labels)
            ref = direct(c,t)
            print(level, j, 'active', np.flatnonzero(u.any(0)).tolist())
            for name, pool in [('native', native), ('center+native', np.unique(np.vstack((a,native)),axis=0))]:
                obs, status = ascend(c, w, pool)
                assert status == 'stop'
                print(name, [int((v != t).sum()) for v in obs],
                      [round(float((direct(c, v)-ref)@w/ref[:15].mean()), 7) for v in obs], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
