# SPDX-License-Identifier: GPL-3.0-or-later
"""Require raw timing agreement and LS stability, then direct joint
Walsh confirmation, then positivity under every single omission
(primary). Reject exact loss, new wrong, block deterioration or null
delivery. Require disjoint gain. Report earlier bit veto separately."""
import subprocess
import gate516
from pair518 import decide, digits, evidence, deletion


def select(v,adj,native):
    j,bit,gaps = decide(v,adj,native)
    if j is None:
        return None,bit
    bits,_,corr,used = native
    s,d = digits(bits)[1],v.d[j]
    margin = evidence(corr,used,s,d)[1].sum()
    worst = deletion(corr,used,s,d).min()
    print('previous',bit,'LS',gaps,'joint',margin,'minimum',worst,flush=True)
    if min(gaps)<=0:
        return None,'LS veto'
    label = 'base veto' if margin<=0 else ('accept' if worst>0 else 'unstable')
    return gate516.unpack(d),label


def jobs():
    profile = (gate516.profile.replace('5161001','5184001')
               .replace('5151006,5151157,5141021','5181023,5181429')
               .replace('6,6,8','6,8').replace('group<3','group<2')
               .replace('+(group==1)',''))
    name = gate516.root/'profile518b'
    name.with_suffix('.cpp').write_text(profile)
    subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(name.with_suffix('.cpp')),
                    '-o',str(name)],check=True)
    fades = list(map(int,subprocess.check_output([name],text=True).split()))
    payloads = [s for s in range(5185001,5186001) if len(gate516.fixture(s))==90][:4]
    assert len(set(fades))==len(payloads)==4
    for j,fade in enumerate(fades):
        signal = (payloads[j],fade,5186001+j,-1 if j<2 else 2)
        for mode in ('single','null'):
            yield signal,mode
    yield (5182006,5181023,5186005,-1),'single'
    yield (5182388,5181429,5186006,2),'single'


if __name__=='__main__':
    gate516.select = select
    for signal,mode in jobs():
        gate516.test(signal,mode)
