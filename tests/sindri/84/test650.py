"""Frozen endpoint checks. Counts are over coded positions before Viterbi."""
from pathlib import Path
import subprocess
import sys


def read(*paths):
    pairs={}
    for line in subprocess.check_output([Path(sys.argv[1]).resolve(),*paths],text=True).splitlines():
        name,*row,state=line.rsplit(' ',13)
        native,side,p,errors,tail,n,neg,z,rneg,rz,opp,oz=map(int,row)
        assert side not in pairs.setdefault(name,{})
        pairs[name][side]=(p,errors,tail,n,neg,z,rneg,rz,opp,oz,state)
        assert native in (0,4)
        if state=='absent':
            assert p==-1
    assert all(set(v)=={0,1} for v in pairs.values())
    return pairs


assert __debug__
rows=read()
assert len(rows)==30
for key,sides in rows.items():
    seed,label=key.split('-')
    if label in ('legacy','control'):
        assert all(r[-1]=='absent' for r in sides.values())
        continue
    side=int(label in ('startup','old','short','long','cut'))
    assert sides[1-side][-1]=='absent'
    p,e,t,n,neg,z,rneg,rz,opp,oz,state=sides[side]
    if label in ('old','short','long','cut'):
        assert (p,e,t,n)==(1424,1424 if label=='old' else 1423,0,1120)
        assert neg=={'old':1114,'short':1114,'long':10,'cut':0}[label]
    else:
        size=int(label[1:]) if label.startswith('m') else 249 if label=='boundary' else 200
        assert p==8*size and e==0 and t==(-1 if label=='boundary' else 0)
        if label in ('partial','boundary','m248'):
            assert n==0 and state==('empty' if label=='m248' else 'incomplete')
            continue
        assert n==2*((-p-176)%720) and neg==0
    assert z==rz==oz==0 and rneg==4*neg and opp==n-neg
    assert state==('negative' if neg else 'positive')
print('28 fresh controls and two old decoys verified')
if len(sys.argv)>2:
    paths=sorted(p.parent for p in Path(sys.argv[2]).glob('*/*/eq.file'))
    old=read(*paths)
    assert len(old)==24
    seen=[]
    for key,sides in old.items():
        for side,r in sides.items():
            if r[-1]=='absent':
                continue
            assert r[:4]==(1600,0,0,768)
            seen.append((side,r[4],r[5]))
    assert sorted(seen)==sorted([(0,0,0)]*8+[(1,0,0)]*8+
                                 [(1,7,0),(0,6,2),(0,5,0),(0,8,0)])
    print('24 retrospective files verified')
