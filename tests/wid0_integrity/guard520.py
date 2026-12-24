# SPDX-License-Identifier: GPL-3.0-or-later
"""Conservative 519 veto only. Compare stock, 519 twice, guarded 519.
Require a disjoint exact gain over stock and no lost exact deliveries,
new wrongs, worsened blocks or null deliveries. No fallback. Exclude
the final two correlated SNR probes from independent evaluation."""
import numpy as np
import gate516
import subprocess
from trial519 import source
from rival520 import refits, shift, offsets
from vote520 import terms, reductions, decide


def select(v,adj,native):
    a,label,gaps = decide(v,adj,native)
    if a is None:
        return None,label
    stock = gate516.digits(native[0])[1]
    def supported(j):
        full,omit = reductions(terms(*native[2:],stock,v.d[j])[-1])
        return full>0 and omit.min()>0
    if not supported(a) or min(gaps)<=0:
        return None,'519 veto'
    edit = gate516.unpack(v.d[a])
    bank = shift(v)
    other = None
    joint = np.ones(40,dtype=bool)
    for k in offsets(v,adj,bank)[1:]:
        top,models = refits(v,bank(k))
        assert top[0]==a
        if other is None:
            other = top[1]
        if top[1]!=other:
            return edit,'accept'
        for full,leave in models:
            if min(full[:2])<=max(full[2:16]) or np.any(leave[:2].max(0)<=leave[2:16].max(0)):
                return edit,'accept'
            joint &= leave[1]>leave[0]
    if joint.any() and supported(other):
        return edit,'pair veto'
    return edit,'accept'


def jobs():
    binary = gate516.root/'profile520b'
    path = binary.with_suffix('.cpp')
    profile = source.replace('5191001','5204001').replace('5181023','5201303')
    profile = profile.replace('240,240,320','200,240,320').replace('280,320,360','240,320,360')
    path.write_text(profile.replace('group<3','group<2'))
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(path),'-o',str(binary)],check=True)
    fades = list(map(int,subprocess.check_output([binary],text=True).split()))
    payloads = [s for s in range(5205001,5206001) if len(gate516.fixture(s))==90][:4]
    assert len(set(fades)) == len(payloads) == 4
    for j, fade in enumerate(fades):
        signal = (payloads[j],fade,5206001+j,(3,4,2.9,3.1)[j])
        for mode in ('single','null'):
            yield signal,mode
    for snr in (2.8,3.2):
        yield (5152585,5151157,5153008,snr),'single'


if __name__=='__main__':
    gate516.select = select
    for signal,mode in jobs():
        gate516.test(signal,mode)
