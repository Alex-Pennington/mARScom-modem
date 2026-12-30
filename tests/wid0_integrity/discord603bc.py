# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the partial block separately when released payloads disagree."""
from partial603bb import (Path,sys,run,TemporaryDirectory,pack,flags,image,
                          MANIFEST,json,score,classify)

MASK = pack('ffffffff00',0)
PRIOR = {4800095,4802039,4900264,4904314,4904523,4907115,4800463,4801597,
         4800542,4805240,4903891,4909075,4907151,4905693,4909872,4908900}


def split(x,y):
    delta = x^y
    return (delta&MASK).bit_count(),(delta&~MASK).bit_count()


def check(r,order,probe):
    t,truth,pair = r
    with TemporaryDirectory() as tmp:
        _,(_,ref,arms),log = run(t,order,Path(tmp)/'wave',exe=probe)
    assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
    for k,arm in enumerate(arms):
        if not arm[2]:
            print(t[0],k,'missing',flush=True)
            continue
        assert arm[3]==len(truth)*4 and arm[3]%40==32
        j = arm[3]//40
        row = [list(map(int,l.split()[-5:])) for l in log
               if l.startswith(f'Stage {k} ')][j]
        _,mid,u,v,out = row
        assert out==pack(arm[-1]+'4b',j)
        warning = bool(flags([row]))
        values = [split(x,out) for x in (mid,u,v)]
        print(t[0],k,score(r)[k],split(out,pack(ref+'4b',j)),
              warning,values,flush=True)


def report(root,probe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        exact,bad = [],[]
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,truth,arms = r
                if t[0]<(4800000 if order==1 else 4900016) or len(truth)%10!=8:
                    continue
                if classify(r)==(False,False) and t[0] not in PRIOR:
                    exact.append(r)
                if classify(r) is None and any(a[1:4]==[1,1,len(truth)*4]
                                              and a[-1][-8:]!=truth[-8:] for a in arms):
                    bad.append(r)
        assert [r[0][0] for r in bad]==([4809615] if order==1 else [4903103])
        for r in [*bad,exact[0],exact[-1]]:
            check(r,order,probe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
