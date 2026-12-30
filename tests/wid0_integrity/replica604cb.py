# SPDX-License-Identifier: GPL-3.0-or-later
"""Second noise-step implementation with uninstrumented 604ab receive code."""
from unittest.mock import patch

from region604bz import Path, sys, np, SEEDS, cases, kit, replay, prefix


def build(exe):
    original = kit.replace

    def edit(f, key, value):
        if f.name == 'appe_channel.h' and 'redraw' in value:
            value = '''
        // mask 0 remains weak, 2 switches after block 0, 3 at payload start.
        const long boundary = mask604 == 0 ? long(y.size()) :
            std::lround((payload604 + (mask604 == 2 ? 40*32*4 : 0)) * (1.+1e-6*c.ppm));
        const double high_var = st.span.power / std::pow(10.0, .8) * (fs/2.0) / c.noise_bw_hz;
        Rng noise(c.seed, 1);
        for (long n=0; n<boundary; ++n) y.at(n) += sd * noise.normal();
        for (long n=boundary; n<long(y.size()); ++n) y[n] += std::sqrt(high_var)*noise.normal();'''
        original(f, key, value)

    with patch.object(kit, 'replace', edit):
        kit.build(exe)


def grade(t, low, mixed):
    def record(r):
        _, identified, eom, pos, _, out = r
        n, errors = prefix(t, out)
        if eom:
            kind = 'E' if identified and pos == len(t)*4 and out == t else 'W'
        else:
            kind = 'M' if identified else 'ID'
        return kind, pos, n, errors
    before, after = record(low), record(mixed)
    same = (len(low[-1]) >= 10 and low[-1][:10] == mixed[-1][:10])
    copied = (same and before[0] == 'M' and low[-1][:10] != t[:10]
              and after[0] == 'W' and mixed[1] and mixed[3] == len(t)*4
              and len(mixed[-1]) == len(t) and mixed[-1].startswith(low[-1]))
    return before, after, same, copied


def report(d):
    exe = d/'replica604cb'
    build(exe)
    for seed in (30126414, 30126412, *range(30126421, 30126425)):
        row = list(dict(cases())[f'low-{SEEDS.get(seed, SEEDS[30126414])}'])
        row[0], row[1] = seed, -3
        order = row[-1]
        if seed in SEEDS:
            row[-1] = order+20
            orig, _ = replay(d, d/'block604ca', row)
            replica, _ = replay(d, exe, row)
            assert replica == orig
            t = replica[1]
            for arm in replica[2]:
                assert arm[:4] == (1, 1, 1, len(t)*4) and len(arm[-1]) == len(t)
                errors = 29 if seed == 30126414 else 0
                assert prefix(t, arm[-1])[1] == errors and arm[-1][10:] == t[10:]
            print('replicated', seed, errors, flush=True)
            continue
        results, waves = [], []
        for mask in (0, 2, 3):
            row[-1] = order + mask*10
            result, _ = replay(d, exe, row)
            results.append(result)
            waves.append(np.fromfile(d/'wave', dtype=np.float64))
        assert len({r[1] for r in results}) == 1
        t = results[0][1]
        start, cut = [int(x*(1+row[3]*1e-6)+.5) for x in (8832, 13952)]
        for i, n in [(1, cut), (2, start)]:
            np.testing.assert_array_equal(waves[0][:n], waves[i][:n])
            assert not np.array_equal(waves[0][n:], waves[i][n:])
        for arm in range(2):
            low, mixed, high = [r[2][arm] for r in results]
            print(seed, arm, len(t)*4, *grade(t, low, mixed), grade(t, low, high)[1], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
