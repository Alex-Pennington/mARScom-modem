# SPDX-License-Identifier: GPL-3.0-or-later
"""Repeat the frozen trial519 rule on four disjoint signals and nulls.
Match block 8 at +2 and +3 dB around one gain and one regression.
Exclude the two new-noise conditional draws from disjoint inference.
Require an additional exact gain with zero exact loss, newly wrong
delivery, worsened block or null acceptance."""
import subprocess
from trial519 import source, gate516, select


def jobs():
    profile = (source.replace('5181023,5151157,5181429', '5191425,5181429')
               .replace('240,240,320', '320,320').replace('280,320,360', '360,360')
               .replace('group<3', 'group<2').replace('5191001', '5194001'))
    binary = gate516.root/'profile519b'
    path = binary.with_suffix('.cpp')
    path.write_text(profile)
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(path),'-o',str(binary)],check=True)
    fades = list(map(int,subprocess.check_output([binary],text=True).split()))
    payloads = [s for s in range(5195001,5196001) if len(gate516.fixture(s))==90][:4]
    assert len(set(fades)) == len(payloads) == 4
    for j, fade in enumerate(fades):
        signal = (payloads[j],fade,5196001+j,2+j%2)
        for mode in ('single','null'):
            yield signal,mode
    yield (5192291,5191425,5196005,3),'single'
    yield (5182388,5181429,5196006,2),'single'


if __name__ == '__main__':
    gate516.select = select
    for signal,mode in jobs():
        gate516.test(signal,mode)
