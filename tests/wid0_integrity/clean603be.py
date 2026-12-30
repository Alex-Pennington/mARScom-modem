# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint exact controls for disagreement with the released partial word."""
from final603bd import Path,sys,image,MANIFEST,json,residual,score,run,TemporaryDirectory,pack
from discord603bc import PRIOR

SEEN = PRIOR | {4800007,4810366,4900044,4910367,4800010,4810362,4900024,4910361}


def select(files,arch):
    groups = {3:[],4:[]}
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in SEEN or (arch=='x86_64' and t[0]<4900016) or
                    t[1]!=-3 or score(r)!='EEE' or min(x[5] for x in arms)<1):
                continue
            label = residual(r)
            if label and label[0] in groups:
                groups[label[0]].append(r)
    for m,group in groups.items():
        print(arch,m,len(group),flush=True)
        assert len(group)>=2
        yield group[0]
        yield group[-1]


def distances(row,m):
    mask = pack('ff'*m+'00'*(5-m),0)
    return [((d&mask).bit_count(),(d&~mask).bit_count())
            for d in (x^row[-1] for x in row[1:4])]


def check(r,order,probe):
    t,truth,pair = r
    with TemporaryDirectory() as d:
        _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=probe)
    assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
    for k,arm in enumerate(arms):
        j,bits = divmod(arm[3],40)
        assert bits in (24,32)
        row = [list(map(int,l.split()[-5:])) for l in log
               if l.startswith(f'Stage {k} ')][j]
        assert row[-1]==pack(arm[-1]+'4b65',j)
        print(t[0],k,j,arm[5:8],distances(row,bits//8),flush=True)


def report(root,probe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        for r in select(files,arch):
            check(r,order,probe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
