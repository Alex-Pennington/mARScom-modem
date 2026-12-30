# SPDX-License-Identifier: GPL-3.0-or-later
"""Keep weak preamble. Cross noise levels on the first block and remainder."""
from region604bz import build_probe, cross, kit, cases, SEEDS, replay, prefix, verify, Path, sys, np
from truth603q import pack


def split(d):
    cross(d)
    f = d/'channel/appe_channel.h'
    kit.replace(f, 'const int region=i<begin ? 1 : 2;', '''
            const long cut=std::lround((payload604+5120)*(1.0+c.ppm*1e-6));
            const int region=i<begin ? 0 : i<cut ? 1 : 2;''')
    h = d/'m110d/appd_walsh.h'
    k = '        if (!weak_block && bq < 0.32 && ip->input_bits == 40 && alt_wins) {'
    kit.replace(h, k, '        const auto before604=refined;\n'+k)
    kit.replace(h, 'for(const auto &word:{v,refined})', 'for(const auto &word:{v,before604,refined})')


def measure(t, arm, native, log):
    acq, correct, end, pos, blocks, out = native
    assert acq and correct and len(out) >= 10
    first, = [x.split() for x in log if x.startswith(f'Wordby {arm} 0 ')]
    stages = tuple(map(int, first[3:]))
    assert len(stages) == 3 and stages[2] == pack(out, 0)
    errors = [(x^int(pack(t, 0))).bit_count() for x in stages]
    n, wrong = prefix(t, out)
    assert wrong >= errors[2]
    exact = bool(end and pos == len(t)*4 and t == out)
    return stages, (blocks, end, pos, n, wrong, errors, exact)


def report(d):
    exe = d/'block604ca'
    build_probe(exe, split)
    for seed in (30126414, 30126412):
        row = list(dict(cases())[f'low-{SEEDS[seed]}'])
        row[0], row[1] = seed, -3
        order = row[-1]
        low, _ = replay(d, d/'baseline', row)
        row[-1] = order+20
        high, _ = replay(d, d/'region604bz', row)
        anchors = {0: low, 3: high}
        waves, results = [], []
        for mask in range(4):
            row[-1] = order+10*mask
            result, log = replay(d, exe, row)
            if mask in anchors:
                assert result == anchors[mask]
            _, t, arms = result
            assert low[1] == t
            waves.append(np.fromfile(d/'wave', dtype=np.float64))
            results.append([])
            for arm, native in enumerate(arms):
                stages, stats = measure(t, arm, native, log)
                results[-1].append(stages)
                print(seed, mask, arm, stats, flush=True)
        start, cut = [int(x*(1+row[3]*1e-6)+.5) for x in (8832, 13952)]
        for x in waves[1:]:
            np.testing.assert_array_equal(x[:start], waves[0][:start])
        print(seed, 'residual', verify(waves, cut))
        for a, b in [(0, 2), (1, 3)]:
            print('fixed first level', a, 'stage distances',
                  [[(x^y).bit_count() for x,y in zip(left, right)]
                   for left, right in zip(results[a], results[b])])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
