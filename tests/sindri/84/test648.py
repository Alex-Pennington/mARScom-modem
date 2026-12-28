"""Check the frozen codec test and separate sensitivity controls."""
from pathlib import Path
import subprocess
import sys


def rows(*args):
    return [line.split() for line in subprocess.check_output(
        [Path(sys.argv[1]).resolve(), *args], text=True).splitlines()]


assert __debug__
base = rows()
assert len(base) == 36
for seed in ('6480101','6480102'):
    cases = {(k,int(i),int(n)):list(map(int,z)) for s,k,i,n,*z in base if s==seed}
    assert len(cases)==18
    for i,n in [(0,0),(0,288)]+[(f,m) for f in (8,116) for m in (24,136,140,141,144,148,160)]:
        off,opp,a,ma,za,b,mb,zb,c,mc,zc = cases['both',i,n]
        assert off==(4 if n==288 else 0) and opp==(n if i else 0)
        assert (c,mc,zc)==(0,0,0)
        if i and n>=136:
            assert 322<=min(a,b)<=max(a,b)<=379 and 854<=za==zb<=983
        else:
            assert a==0 and b>=685 and ma==0 and mb==6
    x,y=cases['data',8,160],cases['probe',8,160]
    assert x[1]==0 and x[2:5]==x[8:] and x[2]>300
    assert y[1]==160 and y[2]==0 and y[5]>=685 and y[8:]==x[2:5]
    assert y[3]<y[6]

stress=rows('--startup')
assert len(stress)==48
assert len({tuple(r[:4]) for r in stress})==48
for mode,s,j,k,*z in stress:
    off,opp,a,ma,za,b,mb,zb,c,mc,zc=map(int,z)
    n=int(k)
    assert off==opp==0 and a==c and ma==mc and za==zb==zc
    if j=='0':
        assert a==0 and b>=685 and mb==6-n
        assert (ma,za)==((n,0) if mode=='flip' else (0,n))
    else:
        assert ma<mb and a==(1 if mode=='flip' and n==6 else 0)
cross=rows('--cross')
assert len(cross)==len({tuple(r[:4]) for r in cross})==8
for _,s,a,b,*z in cross:
    off,opp,e,m,_,f,h,*rest=map(int,z)
    assert off==e==0 and opp==160*int(b)
    assert (m,h)==((4,2) if a=='1' else (0,6))
    assert f>=685 and (a!='1' or f==686)
print('36 frozen, 48 startup and 8 crossed cases verified')
for arg in sys.argv[2:]:
    root=Path(arg)
    paths=sorted(p.parent for p in root.glob('*/*/eq.stream'))
    assert len(paths)==22
    old=rows(*paths)
    assert len(old)==22
    for _,*z in old:
        off,opp,a,ma,za,b,mb,zb,c,mc,zc=map(int,z)
        assert min(a,b)==c==0 and max(a,b)>=685 and abs(ma-mb)==6
        assert (opp>140)==(mb<ma)==(b==0)
    print(root.name,'22 retrospective prefix checks verified')
