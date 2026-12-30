# SPDX-License-Identifier: GPL-3.0-or-later
"""Grade residual payload bytes separately and check post-recovery disagreement."""
from partial603bb import Path,sys,Counter,run,TemporaryDirectory,pack,image,MANIFEST,json,score


def residual(r):
    _,truth,arms = r
    m = len(truth)%10
    if not m or any(a[1:4]!=[1,1,len(truth)*4] for a in arms):
        return None
    assert all(len(a[-1])==len(truth) for a in arms)
    a,p = [x[-1][-m:] for x in arms]
    return m//2,a!=truth[-m:],p!=truth[-m:],a!=p


def check(order,r,probe):
    t,truth,pair = r
    with TemporaryDirectory() as d:
        _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=probe)
    assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
    for k,arm in enumerate(arms):
        assert arm[3]%40==24
        j = arm[3]//40
        row = [list(map(int,l.split()[-5:])) for l in log
               if l.startswith(f'Stage {k} ')][j]
        first,mid,u,v,out = row
        assert out==pack(arm[-1]+'4b65',j)
        errors = [(w^pack(ref+'4b65',j)).bit_count() for w in row]
        print(t[0],k,j,score(r)[k],errors,'training disagreement',mid!=u or mid!=v,
              'overwrite',mid!=out,'flag',any(w!=out for w in (mid,u,v)),flush=True)


def report(root,probe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        counts = Counter()
        exact,bad = [],[]
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                if r[0][0]<(4800000 if order==1 else 4900016):
                    continue
                label = residual(r)
                if label is None:
                    continue
                counts[label]+=1
                if label[0]==3:
                    if any(label[1:3]):
                        bad.append(r)
                    elif score(r)=='EEE':
                        exact.append(r)
        print(arch,counts,flush=True)
        for r in [*bad,exact[0],exact[-1]]:
            check(order,r,probe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
