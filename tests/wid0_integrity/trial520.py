# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen 520 diagnostic only. Six independent synthetic pairs plus
four excluded sensitivity cases. Stock, fallback twice, 519.
Require an incremental exact gain over 519 and reject any exact loss,
new wrong, block deterioration or null output vs stock or 519."""
import subprocess
import gate516
from trial519 import source
from fallback520 import select


def jobs():
    binary = gate516.root/'profile520'
    path = binary.with_suffix('.cpp')
    path.write_text(source.replace('5191001','5201001'))
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(path),'-o',str(binary)],check=True)
    fades = list(map(int,subprocess.check_output([binary],text=True).split()))
    payloads = [s for s in range(5202001,5203001) if len(gate516.fixture(s))==90][:6]
    assert len(set(fades)) == len(payloads) == 6
    for j, fade in enumerate(fades):
        signal = (payloads[j],fade,5203001+j,(-1,0,3,4,2,3)[j])
        for mode in ('single','null'):
            yield signal,mode
    for noise,snr in [(5203007,3),(5203008,3),(5153008,2.9),(5153008,3.1)]:
        yield (5152585,5151157,noise,snr),'single'


if __name__=='__main__':
    gate516.select = select
    for signal,mode in jobs():
        gate516.test(signal,mode)
