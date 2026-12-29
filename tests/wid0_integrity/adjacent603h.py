# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen adjacent finger test. Changes are confined to scratch headers."""
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from width603g import ROOT, build, observe, ramp

EXTRA = '''
        if (nsym == 40 && !weak_block && bq < 0.32 && !alt_wins) {
            auto improvement = [&](int o) {
                auto trained = [&](int j) {
                    const int d = 2 * interleaved[2*j] + interleaved[2*j+1];
                    return corr[j][4*o+d];
                };
                double delta = 0;
                for (int i=0; i<nsym; ++i) {
                    cplx gain = 0;
                    double sum = 0;
                    for (int j=std::max(0,i-8); j<=std::min(nsym-1,i+8); ++j) {
                        if (j==i) continue;
                        const double w = 9-std::abs(j-i);
                        gain += w*trained(j);
                        sum += w;
                    }
                    delta += std::norm(trained(i))-std::norm(trained(i)-gain/sum);
                }
                return delta;
            };
            const double left = improvement(R-1), right = improvement(R+1);
            if (left != right && std::max(left,right)>0)
                for (int i=0; i<nsym; ++i) used[i][left>right ? R-1 : R+1] = true;
        }
'''


def insert(source):
    marker = '        std::vector<double> rescored(nbits);'
    return ramp.timing.b.once(source, marker, EXTRA+marker)


ANCHORS = [(29120102, -1, 15), (29120103, -1, -1), (29120104, -1, 15),
           (29120107, -1, 28), (29120103, 1, 5), (29120107, 1, 0)]
HELD = [(seed, arm, None) for seed in range(29120111, 29120115) for arm in (0, 1, -1, None)]


def run(out):
    gains = [0, 0]
    for k, (seed, arm, expected) in enumerate(ANCHORS+HELD):
        bits, base, noise, start = ramp.fixture(out, out, seed)
        signal = np.zeros_like(base) if arm is None else base
        if arm:
            signal = ramp.fourier(base, ramp.delay(len(base), start, arm))[0]
        wave = out/'wave'
        (signal+noise).tofile(wave)
        pair = {w: observe(out, w, wave, bits if arm is not None else None)
                for w in ((24, 'adj') if k%2 == 0 else ('adj', 24))}
        a, b = pair[24], pair['adj']
        print(seed, arm, a[:4], b[:4], 'same', a[-1] == b[-1], flush=True)
        if expected is not None:
            assert a[1] == expected and (expected != -1 or a[0] == 'M')
        if ((a[0] == 'E' and b[0] != 'E') or
                (b[0] == 'W' and (a[0] != 'W' or a[-1] != b[-1])) or
                (arm is None and (a[0], b[0]) != ('M', 'M')) or
                (expected == -1 and a[-1] != b[-1])):
            print('STOP', k+1, 'integrity screen failed')
            return
        gains[int(expected is None)] += int(a[0] != 'E' and b[0] == 'E')
    print('selected and fresh gains', gains, 'preliminary', all(gains))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        out = Path(tmp)
        ramp.build(ROOT, out)
        build(out, 'adj', insert)
        run(out)
