# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the actual location of recovery in exact messages with changes."""
from clean603be import (Path,sys,image,MANIFEST,json,residual,score,run,
                        TemporaryDirectory,pack,SEEN,distances)
from marker603ak import build,change,trace

PRIOR = SEEN | {4800235,4810150,4800261,4810302,4900242,4910297,4900261,4909964}


def observe(s):
    k = '    RecoveryTimer timer;'
    return change(trace(s),k,r'''
    std::fprintf(stderr,"Entered %d %ld\n",int(use_predict),block);
'''+k)


def select(files,arch):
    groups = {3:[],4:[]}
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in PRIOR or (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1):
                continue
            label = residual(r)
            if label and label[0] in groups:
                groups[label[0]].append(r)
    for m,g in groups.items():
        print(arch,m,len(g),flush=True)
        if g:
            yield g[0]
        if len(g)>1:
            yield g[-1]


def check(r,order,exe):
    t,truth,pair = r
    with TemporaryDirectory() as d:
        _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=exe)
    assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
    for k,arm in enumerate(arms):
        j,bits = divmod(arm[3],40)
        calls = [int(l.split()[2]) for l in log if l.startswith(f'Entered {k} ')]
        stages = [l.split() for l in log if l.startswith(f'Stage {k} ')]
        positions = [int(x[2]) for x in stages]
        assert len(set(calls))==len(calls)==arm[5] and set(calls)<=set(positions)
        row = list(map(int,stages[j][-5:]))
        assert row[-1]==pack(truth+'4b65',j)
        changed = [i for i,x in enumerate(stages) if x[-4]!=x[-1]]
        assert len(changed)==arm[6]-arm[7]
        print(t[0],k,j,[positions.index(p) for p in calls],changed,
              distances(row,bits//8),flush=True)


def report(root,d):
    files = image(root,MANIFEST)
    build(d,observe)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,arch):
            check(r,order,d/'probe')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
