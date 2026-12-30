# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint second order statistic per frozen 604ar cell, at -5 and -3."""
from repair604ar import Path,sys,image,MANIFEST,json,score,run,TemporaryDirectory,pack,sha256,roster
from echo604as import distinct


def select(root):
    groups = {(o,l,s):(n,r[0][0]) for o,l,s,n,r in roster(root) if l in (-5,-3)}
    files = image(root,MANIFEST)
    for (o,l,s),(n,first) in groups.items():
        arch = 'arm64' if o==1 else 'x86_64'
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (o==1 or r[0][0]>=4900016) and len(r[1])%10==0
                and r[2][0][3]==len(r[1])*4 and r[2][0][6]>0
                and r[0][1]==l and score(r)==s]
        rows.sort(key=lambda r:sha256(f'604ar-{r[0][0]}'.encode()).digest())
        assert len(rows)==n>=2 and rows[0][0][0]==first
        yield o,s,rows[1]


def report(root,exe):
    seen = set()
    for order,label,(t,truth,pair) in select(root):
        assert t[0] not in seen
        seen.add(t[0])
        with TemporaryDirectory() as d:
            _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=exe)
        assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
        arm = arms[0]
        stages = [l.split() for l in log if l.startswith('Stage 0 ')]
        calls = [l.split()[2] for l in log if l.startswith('Entered 0 ')]
        positions = [s[2] for s in stages]
        assert len(set(calls))==len(calls)==arm[5] and set(calls)<=set(positions)
        assert sum(s[-4]!=s[-1] for s in stages)==arm[6]-arm[7]
        print(t[0],label,len(calls),flush=True)
        for p in calls:
            j = positions.index(p)
            if j>=len(truth)//10:
                print('outside payload',j)
                continue
            values = list(map(int,stages[j][-5:]))
            assert values[-1]==pack(arm[-1],j)
            take = distinct(*values)
            target = pack(truth,j)
            print(j,'switch',take,'errors',[(v^target).bit_count() for v in values],
                  'agree',values[2]==values[3],flush=True)
    assert len(seen)==8


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
