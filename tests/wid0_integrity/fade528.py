# SPDX-License-Identifier: GPL-3.0-or-later
"""Small conditional stress check. Choose fades without waveforms or decoding."""
import subprocess
import sys
from blind528 import work, check, np

source = r'''
#include <cstdio>
inline int draw_order=1;
#include "channel/appe_channel.h"
void emit(int seed) {
    appe::Rng size(seed,13), path(seed,100);
    int bytes=12+int(size.uniform()*49);
    if(bytes<40)return;
    int blocks=(bytes*8+32+39)/40;
    int n=3840+6912+5120*blocks;
    auto g=appe::fading_gains(1+long((n-1)*1.000020),9600,.5,0,path);
    std::printf("%d %d",seed,bytes);
    // Nominal 0.2 s lead, three 576-chip frames, 40 x 32 chips per block.
    for(int i=1920+64;i<n-1920;i+=128)
        std::printf(" %.10g",std::abs(g[std::lround(i*1.000020)]));
    std::puts("");
}
int main(){
    emit(5270801);
    for(int j=5281001;j<=5281128;j++)emit(j);
}
'''


def choose():
    subprocess.run(['g++','-std=c++17','-O2','-static','-ffp-contract=off',
                    '-Iagree526','-x','c++','-', '-o',work/'fade'],input=source,text=True,check=True)
    lines = subprocess.check_output([work/'fade'], text=True).splitlines()
    options = []
    for line in lines:
        seed, size, *g = line.split()
        seed, size = int(seed), int(size)
        g = np.asarray(g, dtype=float)
        pre = np.mean(g[:54]**2)**.5
        power = g[54:].reshape(-1,40)
        rms = np.mean(power**2, axis=1)**.5
        assert len(rms) == (size*8+71)//40
        if seed == 5270801:
            reference = power[7]
            print('reference', pre, rms, reference[::5])
            continue
        # Ignore channels with a second deep fade, weak preamble or fragile marker.
        if pre < .85 or min(rms[-2:]) < .65:
            continue
        j = int(np.argmin(rms))
        if j < 1 or j >= len(rms)-2 or np.min(np.delete(rms,j)) < .40:
            continue
        distance = np.mean((power[j]-reference)**2)**.5
        options.append((float(distance), seed, j, size, rms[j]))
    chosen = sorted(options)[:4]
    assert len(chosen) == 4
    print('available', len(options), 'chosen', chosen, flush=True)
    return [o[1] for o in chosen]


if __name__ == '__main__':
    seeds = choose()
    if sys.argv[1] == 'run':
        for j, seed in enumerate(seeds):
            check([seed,-3,75,20,1,0,450,2550,'single','10'],1,5281201+j,5281301+j)
    else:
        assert sys.argv[1] == 'select'
