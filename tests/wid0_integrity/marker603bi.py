# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint marker-preserving disagreement diagnostic. No receiver action."""
from hold603bh import Path,sys,image,MANIFEST,json,residual,score,SEEN
from clean603be import run,TemporaryDirectory,pack,distances

EXCLUDE = SEEN | {4803936,4805861,4801506,4806029,4902935,4906024,4905860,4908945}


def warning(training):
    return any(payload>0 and marker==0 for payload,marker in training)


def remaining(files,arch):
    for i in range(648):
        for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
            t,truth,arms = r
            if (t[0] in EXCLUDE or (arch=='x86_64' and t[0]<4900016) or
                    score(r)!='EEE' or arms[0][6]<1 or t[1]!=-5):
                continue
            label = residual(r)
            if label and label[0] in (3,4):
                yield r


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
        entered = positions[j] in calls
        changed = row[1]!=row[-1]
        assert not changed or entered
        train = distances(row,bits//8)[1:]
        print(t[0],k,bits//8,j,entered,changed,train,warning(train),flush=True)


def report(root,exe):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = list(remaining(files,arch))
        assert len(rows)==(2 if order==1 else 5)
        for r in rows:
            check(r,order,exe)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
