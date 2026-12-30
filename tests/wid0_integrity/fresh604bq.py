# SPDX-License-Identifier: GPL-3.0-or-later
"""Fresh paired words. No search decision enters the receiver."""
from labels604ao import Path, sys, np, cases, kit, build, replay, pack, instrument, parse
from controls604bj import best, paths, rescore
from split604bj import fitted, proposals, agreed, evaluate
from ascent604bp import ascend

SEEDS = dict(zip(range(30126411, 30126415), (29126412,29126415,29126416,29126417)))


def capture(d):
    for seed, donor in SEEDS.items():
        row = list(dict(cases())[f'low-{donor}'])
        row[0] = seed
        for level in (-3, 8):
            row[1] = level
            base, _ = replay(d, d/'baseline', row)
            actual, log = replay(d, d/'training', row)
            assert base == actual
            digest, truth, (native, _) = actual
            if level == -3:
                saved = truth, digest
            else:
                assert truth == saved[0] and digest != saved[1]
            count = len(truth)//10
            aligned = native[:4] == (1,1,1,len(truth)*4) and len(native[-1]) == len(truth)
            errors = (int(native[-1],16)^int(truth,16)).bit_count() if aligned else None
            print(seed, level, native[:5], count, aligned, errors, flush=True)
            if not aligned:
                continue
            assert sum(x.startswith('Training 0 ') for x in log) == native[4] >= count
            for j in range(count):
                c, u, labels, soft = parse(log, 0, j)
                t = (pack(truth,j) >> np.arange(40)) & 1
                old = (pack(native[-1],j) >> np.arange(40)) & 1
                np.savez(d/f'{seed}_{level}_{j}.npz', c=c, u=u, labels=labels,
                         soft=soft, t=t, old=old)


def lists(c, u, labels, soft):
    np.testing.assert_array_equal(soft, rescore(c, u, labels))
    m = np.zeros_like(u)
    m[:, u.shape[1]//2] = True
    x, y = rescore(c, m, labels).reshape(40, 2).T/2
    a = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)[0]
    return a, proposals(c, u, best(soft), 24)


def report(d, source):
    _, w = fitted(source)
    for f in sorted(d.glob('3012641*_*.npz')):
        with np.load(f, allow_pickle=False) as record:
            c, u, labels, soft, t, old = [record[k] for k in ('c','u','labels','soft','t','old')]
        a, b = lists(c, u, labels, soft)
        left, x = ascend(c, w, a)
        right, y = ascend(c, w, b)
        pairs = evaluate(c, w, a, b, np.arange(40) % 2 == 0)
        assert x != 'tie' and y != 'tie'
        assert agreed(pairs[0][0], left[0]) and agreed(pairs[0][1], right[0])
        def status(p, q):
            return ('E' if np.array_equal(t, p) else 'W') if agreed(p, q) else '-'
        tags = ''.join(status(p, q) for p, q in (pairs[0], (left[-1],right[-1]), *pairs[1:]))
        print(f.stem, int((old != t).sum()), tags,
              *[int((v != t).sum()) for v in (left[0], left[-1], right[0], right[-1])],
              x, y, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[2]).resolve()
    if sys.argv[1] == 'build':
        kit.build(d/'baseline')
        build(d/'training', instrument)
    elif sys.argv[1] == 'capture':
        assert not list(d.glob('*.npz'))
        capture(d)
    elif sys.argv[1] == 'report':
        report(d, Path(sys.argv[3]))
    else:
        raise ValueError(sys.argv[1])
