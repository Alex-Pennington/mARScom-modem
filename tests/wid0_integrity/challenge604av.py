# SPDX-License-Identifier: GPL-3.0-or-later
"""Third digest-ranked shadow challenge with two separate known traps."""
from timing604au import Path,sys,run,TemporaryDirectory,pack,parse,choose
from repair604ar import image,MANIFEST,json,score,sha256
from residual604at import mismatches

TRAPS = {4802051,4906577}


def panel(root):
    files = image(root,MANIFEST)
    prior,held,traps = set(),[],[]
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order==1 or r[0][0]>=4900016) and len(r[1])%10==0
                and r[2][0][3]==len(r[1])*4 and r[2][0][6]>0]
        for level in (-5,-3):
            for label in ('EEE','WWW'):
                group = sorted((r for r in rows if r[0][1]==level and score(r)==label),
                               key=lambda r:sha256(f'604ar-{r[0][0]}'.encode()).digest())
                prior.update(r[0][0] for r in group[:2])
                held.append((order,group[2]))
                if group[0][0][0] in TRAPS:
                    traps.append((order,group[0]))
    assert {r[0][0] for _,r in traps}==TRAPS
    seeds = {r[0][0] for _,r in held}
    assert len(prior)==16 and len(seeds)==8 and seeds.isdisjoint(prior)
    return held+traps


def judge(stock,pick,target):
    if stock==pick:
        return 'keep'
    if stock==target:
        return 'loss'
    return 'repair' if pick==target else 'damage'


def report(root,exe):
    for order,r in panel(root):
        t,truth,pair = r
        with TemporaryDirectory() as d:
            wave = Path(d)/'wave'
            base,record,_ = run(t,order,wave)
            digest,row,log = run(t,order,wave,exe=exe)
        assert digest==base and row==record and row[1]==truth
        assert row[2]==[a[:8]+a[-1:] for a in pair]
        arm = row[2][0]
        positions = [l.split()[2] for l in log if l.startswith('Stage 0 ')]
        calls = [l.split()[1] for l in log if l.startswith('Compare ')]
        assert len(set(calls))==len(calls)==arm[5] and set(calls)<=set(positions)
        assert len(set(positions))==len(positions)
        print(t[0],score(r),t[1],mismatches(r),len(calls),flush=True)
        for p in calls:
            j = positions.index(p)
            if j>=len(truth)//10:
                print('excluded',j,flush=True)
                continue
            scores = parse(log,j,arm)
            pick,wins = choose(scores)
            stock = next(iter(scores))
            fit = stock if wins[0] is None else wins[0]
            target = pack(truth,j)
            print(j,[ (w^target).bit_count() for w in scores ],
                  [list(scores).index(w) if w is not None else '-' for w in wins],
                  judge(stock,pick,target),judge(stock,fit,target),flush=True)
            for w,v in list(scores.items())[1:]:
                print('delta',*[x-y for x,y in zip(v,scores[stock])],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
