# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed fresh controls selected only by length before waveform generation."""
from marker603bi import Path,sys,run,TemporaryDirectory,pack,distances,warning
from pool_worker import design,score

# First four per remainder from stream 13 starting at 30126300.
GROUPS = [
    (1,4801165,3,[(30126302,48),(30126304,58),(30126308,13),(30126310,13)]),
    (2,4909378,4,[(30126307,34),(30126320,54),(30126330,34),(30126336,44)]),
]


def check(log,k,arm,m):
    j,bits = divmod(arm[3],40)
    assert bits==m*8
    entered = [int(l.split()[2]) for l in log if l.startswith(f'Entered {k} ')]
    stages = [l.split() for l in log if l.startswith(f'Stage {k} ')]
    positions = [int(x[2]) for x in stages]
    assert len(set(entered))==len(entered)==arm[5] and set(entered)<=set(positions)
    row = list(map(int,stages[j][-5:]))
    assert row[-1]==pack(arm[-1]+'4b65',j)
    called = positions[j] in entered
    changed = row[1]!=row[-1]
    assert not changed or called
    dist = distances(row,m)
    return (called,changed,dist,warning(dist[1:]))


def report(probe):
    seen = set()
    for order,source,m,group in GROUPS:
        origin = 'aarch64' if order==1 else 'x86_64'
        template = design(origin)[source%100000]
        assert template[0]==source and len(group)==4
        for seed,size in group:
            assert seed not in seen and size%5==m
            seen.add(seed)
            t = [seed,*template[1:]]
            with TemporaryDirectory() as d:
                wave = Path(d)/'wave'
                digest,base,_ = run(t,order,wave)
                actual,row,log = run(t,order,wave,exe=probe)
            assert digest==actual and base==row and len(row[1])==2*size
            label = score(row)
            print(seed,label,[(a[2:4],a[5:8]) for a in row[2]],flush=True)
            for k,arm in enumerate(row[2]):
                if label[k]=='E':
                    print(k,check(log,k,arm,m),flush=True)
                elif label[k]=='W':
                    delta = (int(arm[-1],16)^int(row[1],16)).bit_count() if arm[3]==size*8 else None
                    print(k,'wrong',delta,flush=True)
    assert len(seen)==8


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
