# SPDX-License-Identifier: GPL-3.0-or-later
"""Check training disagreement in payload only, excluding the refined word."""
from clean603be import Path,sys,image,MANIFEST,json,residual,score,run,TemporaryDirectory,pack,distances

CASES = {4800463:5,4800542:7,4904523:3,4903891:14,4907151:3,4909872:10}


def report(root,probe):
    files = image(root,MANIFEST)
    for seed,n in CASES.items():
        order,arch,start = (1,'arm64',4800000) if seed<4900000 else (2,'x86_64',4900000)
        batch,k = divmod(seed-start,16)
        r = json.loads(files[f'39-{arch}/results/batch-{batch:04d}.json'])[2][k]
        t,truth,pair = r
        assert t[0]==seed and score(r)=='WWW' and residual(r)==(4,True,True,False)
        with TemporaryDirectory() as d:
            _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=probe)
        assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
        for i,arm in enumerate(arms):
            j = arm[3]//40
            row = [list(map(int,l.split()[-5:])) for l in log
                   if l.startswith(f'Stage {i} ')][j]
            assert row[-1]==pack(arm[-1]+'4b',j)
            target = pack(truth+'4b',j)
            assert (row[-1]^target).bit_count()==n
            diffs = distances(row,4)[1:]
            print(seed,i,diffs,[(x^target).bit_count() for x in row[2:4]],
                  'flag',any(a for a,b in diffs),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
