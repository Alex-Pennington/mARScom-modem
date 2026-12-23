# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen repeat of gate516's paired design replacing the omission arm
with shared-training challenges. Reject any exact loss, new wrong,
worsened block or null delivery. Require a disjoint exact gain."""
import gate516 as gate
from shared516 import decide

def selector(view,adj,native):
    base,a,label,_=decide(view,adj,native)
    if label in ('stock','split'):return None,label
    assert a!=base
    return gate.unpack(view.d[a]),'base veto' if label=='base' else label

def jobs():
    profile=(gate.profile.replace('5151006,5151157,5141021','5135113,5151157')
             .replace('6,6,8','8,6').replace('group<3','group<2')
             .replace('5161001','5164001'))
    name=gate.root/'follow'
    name.with_suffix('.cpp').write_text(profile)
    gate.subprocess.run(['g++','-O2','-std=c++17','-Inative516',str(name.with_suffix('.cpp')),
                         '-o',str(name)],check=True)
    fades=list(map(int,gate.subprocess.check_output([name],text=True).split()))
    seeds=[s for s in range(5165001,5166001) if len(gate.fixture(s))==90][:4]
    assert len(set(fades))==len(seeds)==4
    for j,fade in enumerate(fades):
        for mode in ('single','null'):
            yield (seeds[j],fade,5166001+j,3),mode
    yield (5136108,5135113,5166005,3),'single'
    yield (5152585,5151157,5166006,3),'single'

if __name__=='__main__':
    gate.select=selector
    for t,mode in jobs():gate.test(t,mode)
