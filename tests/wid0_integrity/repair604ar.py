# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the dual-training shadow on separate full-word recovery calls."""
from exposed603bf import Path,sys,image,MANIFEST,json,score,run,TemporaryDirectory,pack
from hashlib import sha256


def roster(root):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order==1 or r[0][0]>=4900016) and len(r[1])%10==0
                and r[2][0][3]==len(r[1])*4 and r[2][0][6]>0]
        for level in (-5,-3,-1):
            for label in ('EEE','WWW'):
                group = [r for r in rows if r[0][1]==level and score(r)==label]
                def key(r):
                    return sha256(f'604ar-{r[0][0]}'.encode()).digest()
                if group:
                    yield order,level,label,len(group),min(group,key=key)
                else:
                    yield order,level,label,0,None


def report(root,exe):
    for order,level,label,n,r in roster(root):
        print(order,level,label,n,r[0][0] if r else None,flush=True)
        if r is None:
            continue
        t,truth,pair = r
        with TemporaryDirectory() as d:
            _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=exe)
        assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
        # Prediction is a parity control. Only stock recovery is challenged.
        arm = arms[0]
        calls = [int(l.split()[2]) for l in log if l.startswith('Entered 0 ')]
        stages = [l.split() for l in log if l.startswith('Stage 0 ')]
        positions = [int(x[2]) for x in stages]
        assert len(set(calls))==len(calls)==arm[5] and set(calls)<=set(positions)
        changed = [i for i,x in enumerate(stages) if x[-4]!=x[-1]]
        assert len(changed)==arm[6]-arm[7]
        for p in calls:
            j = positions.index(p)
            if j>=len(truth)//10:
                print('outside payload',j)
                continue
            first,refined,u,v,out = map(int,stages[j][-5:])
            assert out==pack(arm[-1],j)
            take = u==v and u!=out
            target = pack(truth,j)
            print(j,j in changed,'errors',[(w^target).bit_count() for w in
                  (first,refined,u,v,out)],'agree',u==v,'switch',take,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
