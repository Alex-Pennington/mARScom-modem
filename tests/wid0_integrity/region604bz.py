# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross preamble/payload noise amplitudes, holding the random stream fixed."""
import numpy as np

from exits604by import Path, sys, kit, SEEDS, replay, cases, build_probe
from location604by import extend


def cross(d):
    extend(d)
    f = d/'channel/appe_channel.h'
    start = '        const long begin=std::lround((payload604+9*5120)*(1.0+c.ppm*1e-6));'
    kit.replace(f, start, '''
        const long begin=std::lround(payload604*(1.0+c.ppm*1e-6));
        const double hi=std::sqrt(st.span.power/std::pow(10.0,8.0/10.0)*(fs/2.0)/c.noise_bw_hz);''')
    kit.replace(f, 'const int region=i<begin ? 1 : i<end ? 2 : 4;',
                'const int region=i<begin ? 1 : 2;')
    kit.replace(f, 'sd*((mask604 & region) ? b : a)', '((mask604 & region) ? hi : sd)*a')


def prefix(truth, output):
    n = min(len(truth), len(output))
    return (4*n, (int(truth[:n] or '0', 16)^int(output[:n] or '0', 16)).bit_count())


def verify(w, boundary):
    assert len(w) == 4 and 0 < boundary < len(w[0])
    np.testing.assert_array_equal(w[0][:boundary], w[2][:boundary])
    np.testing.assert_array_equal(w[1][:boundary], w[3][:boundary])
    assert not np.array_equal(w[0][:boundary], w[1][:boundary])
    assert not np.array_equal(w[0][boundary:], w[2][boundary:])
    residual = abs(w[0]+w[3]-w[1]-w[2]).max()
    assert residual < 1e-10
    return residual


def report(d):
    exe = d/'region604bz'
    build_probe(exe, cross)
    for seed, donor in SEEDS.items():
        row = list(dict(cases())[f'low-{donor}'])
        row[0] = seed
        order = row[-1]
        assert order in (1, 2)
        base = {}
        for mask, level in [(0, -3), (3, 8)]:
            row[1] = level
            base[mask], _ = replay(d, d/'baseline', row)
        assert base[0][1] == base[3][1]
        row[1] = -3
        waves = []
        for mask in range(4):
            row[-1] = order + 10*mask
            result, log = replay(d, exe, row)
            if mask in base:
                assert result == base[mask]
            waves.append(np.fromfile(d/'wave', dtype=np.float64))
            _, t, arms = result
            assert t == base[0][1]
            for arm, native in enumerate(arms):
                identity, = [x.split() for x in log if x.startswith(f'IDby {arm} ')]
                lock, = [x.split() for x in log if x.startswith(f'Lockby {arm} ')]
                assert int(identity[15]) == 8832 and int(identity[16]) == 17
                blocks = [x.split() for x in log if x.startswith(f'Blockby {arm} ')]
                qual = [round(float(x[5]), 5) for x in blocks]
                print(seed, mask, arm, lock[2], identity[3], identity[13], native[:5],
                      prefix(t, native[-1]), qual, flush=True)
        print(seed, 'residual', verify(waves, int(8832*(1+row[3]*1e-6)+.5)), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
