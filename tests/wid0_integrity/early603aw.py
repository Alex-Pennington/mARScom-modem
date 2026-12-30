# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace pre-marker damage without changing any delivery decisions."""
from marker603ak import Path,sys,pack,run,TemporaryDirectory
from paired603aq import image,MANIFEST,json,score


def sample(row,observer,control):
    arch,record = row
    t,truth,(a,p) = record
    seed = t[0]
    args = t[:-1]+['012']
    order = 1 if arch=='arm64' else 2
    with TemporaryDirectory() as tmp:
        wave = Path(tmp)/'wave'
        digest,before,_ = run(args,order,wave,exe=control)
        sha,after,log = run(args,order,wave,True,exe=observer)
    assert sha==digest and before==after and truth==after[1]
    assert after[2][0]==a[:8]+a[-1:] and a[2:4]==[0,-1]
    assert len(after[2])==3
    assert after[2][1]==p[:8]+p[-1:]
    assert score(record)=={4809470:'MWM',4800183:'MMM',4900993:'MEM',4906352:'MMM'}[seed]
    assert all((r if r[2:4]==a[2:4] else after[2][0])[2:4]==[0,-1]
               for r in after[2])
    if seed==4906352:
        assert not a[1] and a[4]==1 and len(a[-1])==192
        assert all(r[1:5]==[0,0,-1,1] for r in after[2])
        print(seed,'excluded',[(r[1],r[2],r[3],r[4]) for r in after[2]],flush=True)
        return
    i = len(truth)//10-1
    assert len(truth)%10==2 and i>=0
    for k,r in enumerate(after[2]):
        rows = [l.split()[2:] for l in log if l.startswith(f'Stage {k} ')]
        assert r[1] and len(rows)==r[4] and len(rows)>=i+2
        assert r[-1][:10*i]==truth[:10*i]
        assert all(int(x[-1])==pack(r[-1],j) for j,x in enumerate(rows[:i+1]))
        pos,q,alt,*words = rows[i]
        bits = [(int(w)^pack(truth,i)).bit_count() for w in words]
        if r[2]:
            assert r[3]==4*len(truth) and len(r[-1])==len(truth)
            assert r[-1]==p[-1] and r[-1][-2:]==truth[-2:]
        assert r[2:4]==(p if k else a)[2:4]
        assert bits=={4809470:[23,22,22,18,22 if k else 26],
                      4800183:[19,0,0,0,0],4900993:[0]*5}[seed]
        print(seed,k,'EOM',r[2:4],i,pos,q,alt,bits,flush=True)
    print('events',[(l.split()[0],l.split()[1]) for l in log
                    if l.startswith(('Proposal ','Union603 ','Replace603 ','edit '))])


def report(root,observer,control):
    seeds = (4809470,4800183,4900993,4906352)
    files = image(root,MANIFEST)
    selected = {}
    for arch in ('arm64','x86_64'):
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                if r[0][0] in seeds:
                    assert r[0][0] not in selected
                    selected[r[0][0]] = arch,r
    for seed in seeds:
        sample(selected[seed],observer,control)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
