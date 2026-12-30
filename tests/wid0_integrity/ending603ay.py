# SPDX-License-Identifier: GPL-3.0-or-later
"""Check complete pre-EOM words on the remaining P-only releases."""
from collections import Counter
from flag603ax import (Path,sys,run,TemporaryDirectory,pack,flags,image,
                       MANIFEST,json,score,ANCHORS,REMAINING)


def remaining(root):
    files = image(root,MANIFEST)
    seen = set()
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                t,_,(a,p) = r
                if t[0]<(4800000 if order==1 else 4900016) or a[2] or not p[2]:
                    continue
                assert t[0] not in seen and t[8]=='dual'
                seen.add(t[0])
                if t[0] not in ANCHORS+REMAINING:
                    yield order,r
    assert len(seen)==44 and set(ANCHORS+REMAINING)&seen==set(ANCHORS+REMAINING)-{4800183}


def inspect_word(rows,end):
    assert end>=0 and end%8==0 and len(rows)==(end+71)//40
    return flags(rows[:end//40])


def audit(order,r,observer):
    t,truth,(_,pred) = r
    with TemporaryDirectory() as tmp:
        _,(_,ref,(arm,)),log = run(t[:-1]+['1'],order,Path(tmp)/'wave',exe=observer)
    assert arm==pred[:8]+pred[-1:] and arm[1:3]==[1,1]
    rows = [list(map(int,l.split()[-5:])) for l in log if l.startswith('Stage 1 ')]
    assert len(rows)==arm[4] and arm[3]==len(arm[-1])*4
    warnings = inspect_word(rows,arm[3])
    assert truth==ref and arm[3]==len(truth)*4
    k = arm[3]//40
    damage = {}
    for j,row in enumerate(rows[:k]):
        assert row[-1]==pack(arm[-1],j)
        errors = tuple((w^pack(truth,j)).bit_count() for w in row)
        if errors[-1] or j in warnings:
            damage[j] = errors
    tail = arm[-1][10*k:]!=truth[10*k:]
    label = score(r)
    assert (label=='MWM')==(tail or any(x[-1] for x in damage.values()))
    print(t[0],label,k,warnings,damage,tail,flush=True)
    return order,label,bool(warnings)


def report(root,observer):
    counts = Counter(audit(order,r,observer) for order,r in remaining(root))
    assert sum(counts.values())==36
    print(counts)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
