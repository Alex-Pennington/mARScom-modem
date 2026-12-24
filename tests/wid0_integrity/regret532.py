# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc minimax regret. Require a strict win over both unchanged passes
at every timing under both predictors. No edits, no access to payload in pick."""
from smooth532 import project,metrics,np,smooth,root,dest,bank,patch,map529,word,unpack
from stop531 import dest as stop


def decide(z,base,ranked):
    leaders={w for j in range(3) for w in project(z,j)[1:]}
    words=sorted(set(base)|set(ranked)|leaders)
    v=np.stack([np.r_[metrics(z,w)[3:]+1,smooth(z,w)] for w in words])
    regret=(v.max(0)-v).max(1)
    k=int(regret.argmin())
    pick=words[k]
    margin=v[k]-v[[words.index(w) for w in base]].max(0)
    gap=np.diff(np.sort(regret)[:2])[0]
    passed=pick in leaders and margin.min()>1e-10 and v[k].min()>0 and gap>1e-10
    joint=(v[k]>=v.max(0)-1e-10).reshape(2,3).all(axis=0)
    return pick,passed,regret[k],gap,margin,joint


def check(seed,i,folder=None,d=None):
    p=root/str(seed)
    if folder:
        with patch.object(map529,'root',folder):
            z=map529.grid(seed,f'lag{d}',i)
        key=folder/str(seed)/f'lag{d}'
    else:
        z=map529.grid(seed,'stock',i)
        key=stop/str(seed) if (stop/f'{seed}.wide.{i}').exists() else p/'bank'
    t=np.fromfile(p/f'stock.{i}',count=127)
    base=set(map(word,t[7:].astype(int).reshape(3,40)))
    native=key.with_name(key.name+f'.native.{i}')
    if native.exists():
        base.add(int(np.fromfile(native,count=4)[2]))
    ranked=np.fromfile(key.with_name(key.name+f'.wide.{i}')).reshape(-1,2)[1:10,0].astype(int)
    pick,passed,loss,gap,margin,joint=decide(z,base,ranked)
    ref=unpack((p/'reference').read_text())
    truth=word(ref[40*i:40*(i+1)])
    print(seed,i,z.lag,'errors,pass',(truth^pick).bit_count(),passed,'shared wins',joint,'regret, gap, vs original',
          np.round(1000*np.r_[loss,gap,margin],3),flush=True)


if __name__=='__main__':
    for s,i in [(5310204,3),(5320606,1),(5310201,1),(5311209,2)]:
        check(s,i)
    for s,i in [(4806902,2),(5270602,1)]:
        check(s,i)
    for d in [-10,-11]:
        for s,i in [(5320602,5),(5320602,6),(5311203,3),(5311203,4),(5320603,2)]:
            check(s,i,bank if s==5320602 else dest,d)
