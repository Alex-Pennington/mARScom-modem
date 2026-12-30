# SPDX-License-Identifier: GPL-3.0-or-later
"""Blind disagreement on complete words before the terminal block."""
from early603aw import Path,sys,pack,run,TemporaryDirectory,image,MANIFEST,json,score

ANCHORS = (4809470,4800183,4900993)
PAIRS = ((4800004,4801624),(4900156,4909066))


def flags(rows):
    out = {}
    for j,(_,ref,a,b,_) in enumerate(rows):
        if a!=ref or b!=ref:
            out[j] = tuple((x^y).bit_count() for x,y in ((ref,a),(ref,b),(a,b)))
    return out


def audit(record,order,observer):
    t,truth,(_,pred) = record
    with TemporaryDirectory() as tmp:
        _,(_,ref,(arm,)),log = run(t[:-1]+['1'],order,Path(tmp)/'wave',exe=observer)
    assert arm==pred[:8]+pred[-1:] and truth==ref and arm[1]
    rows = [list(map(int,l.split()[-5:])) for l in log if l.startswith('Stage 1 ')]
    assert len(truth)%10==2 and len(rows)==arm[4]==len(truth)//10+1
    prefix = rows[:-1]
    warnings = flags(prefix)
    bad = {}
    for j,words in enumerate(prefix):
        assert words[-1]==pack(arm[-1],j)
        errs = tuple((w^pack(truth,j)).bit_count() for w in words)
        if any(errs):
            bad[j] = errs
    print(t[0],score(record),len(prefix),warnings,bad,flush=True)
    return set(warnings),{j for j,v in bad.items() if v[-1]}


REMAINING = (4800168,4803532,4810055,4901429,4904270,4907387)
LAST = ((4810056,4806978),(4909994,4908212))


def report(root,observer,extra=False):
    pairs = LAST if extra else PAIRS
    files = image(root,MANIFEST)
    targets = (REMAINING if extra else ANCHORS)+sum(pairs,())
    rows = {}
    for order,arch in enumerate(('arm64','x86_64'),1):
        for i in range(648):
            for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                seed = r[0][0]
                if seed in targets:
                    assert seed not in rows
                    rows[seed] = (r,order)
    for w,e in pairs:
        a,b = rows[w][0],rows[e][0]
        assert (score(a),score(b))==('WWW','EEE')
        assert a[0][1:9]==b[0][1:9] and len(a[1])==len(b[1])
    if extra:
        assert all(score(rows[k][0])=='MEM' for k in REMAINING)
    for seed in targets:
        audit(*rows[seed],observer)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for extra in (False,True):
        report(*map(Path,sys.argv[1:]),extra=extra)
