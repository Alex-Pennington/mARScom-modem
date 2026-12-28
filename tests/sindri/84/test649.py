"""Check end-marker controls and optional retrospective full-file traces."""
from pathlib import Path
import subprocess
import sys

exe=Path(sys.argv[1]).resolve()
assert __debug__
lines=subprocess.check_output([exe],text=True).splitlines()
seen=set()
for line in lines:
    seed,marked,decoy,off,size,at,tail,errors,prefix,n,b,t,e,h=map(int,line.split())
    seen.add((seed,marked,decoy))
    assert off==0 and n==size==270 and errors==0
    assert (at,tail,prefix)==((1600,0,0) if marked else (-1,-1,-1))
    late=seed>6490200
    assert e==(1600 if late else 1599)
    if decoy:
        assert (b,h)==((1424,1424) if late else (320,319))
        assert t==0 if decoy==2 else t>0
    else:
        assert b==t==h==-1
assert len(lines)==24
assert seen=={(s,m,d) for s in (6490101,6490102,6490201,6490202)
              for m in range(2) for d in range(3)}
print('12 planned and 12 final-block controls verified')
if len(sys.argv)>2:
    root=Path(sys.argv[2])
    names='normal negative noise early earlyNoise late late33 return33 return151 return273 cut unmarked'
    paths=[root/str(seed)/n for seed in (6470101,6470102) for n in names.split()]
    rows=subprocess.check_output([exe,*paths],text=True).splitlines()
    assert len(rows)==len(paths)
    for path,line in zip(paths,rows):
        off,size,at,tail,errors,prefix,n,b,t,e,h=map(int,line.rsplit(' ',11)[1:])
        assert n==size
        if path.name in ('cut','unmarked'):
            assert n==(180 if path.name=='cut' else 270) and at==b==-1 and errors==0
            continue
        inverted=(path.name in ('early','return151','return273','return33')
                  or (path.name=='earlyNoise' and path.parent.name=='6470101'))
        assert off==4*inverted and size==360
        correct,wrong=((b,t,e,h),(at,tail,errors,prefix)) if inverted else (
            (at,tail,errors,prefix),(b,t,e,h))
        assert correct==(1600,0,0,0) and wrong[0]==-1 and wrong[2]>=1598
    print('24 retrospective 647 file arrays verified')
