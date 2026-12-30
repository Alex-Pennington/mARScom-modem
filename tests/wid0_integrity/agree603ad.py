# SPDX-License-Identifier: GPL-3.0-or-later
"""Try stock agreement only on the two affected anchors and disjoint repairs."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from select603ac import (build,patch,change,run,image,MANIFEST,json,score,
                         reduced,ANCHORS,CONTROL)


def agree(s):
    return change(patch(s),'bool take=fit>0 && margin>0;',
                  'bool take=word==best.second || (fit>0 && margin>0);')


def panel(root):
    files = image(root,MANIFEST)
    for order,arch in enumerate(('arm64','x86_64'),1):
        rows = [r for i in range(648) for r in
                json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if order==1 or r[0][0]>=4900016]
        if order==1:
            for seed in (4806902,4802289):
                row, = [r for r in rows if r[0][0]==seed]
                yield order,reduced(row)
        repairs = [r for r in rows if score(r)=='WEE' and r[2][1][6:8]==[1,1]
                   and r[0][0] not in ANCHORS+CONTROL]
        def rank(r):
            return ((int(r[1],16)^int(r[2][0][-1],16)).bit_count(),r[0][0])
        assert len(repairs)>=4
        for row in sorted(repairs,key=rank)[:4]:
            yield order,reduced(row)


def check(root,d):
    build(d,agree)
    seen = set()
    for order,(t,truth,(a,p)) in panel(root):
        seed = t[0]
        assert seed not in seen
        seen.add(seed)
        with TemporaryDirectory() as tmp:
            _,(_,ref,(old,c)),log = run(t[:-1]+['12'],order,Path(tmp)/'wave',exe=d/'probe')
        assert truth==ref and old==p
        assert a[:5]==p[:5]==c[:5] and c[:4]==[1,1,1,len(truth)*4]
        assert len(c[-1])==len(truth)
        events = [l.split()[1:] for l in log if l.startswith('Union603 ')]
        assert len(events)==c[7]
        err = [(int(x[-1],16)^int(truth,16)).bit_count() for x in (a,p,c)]
        print(seed,err,'stock match',a[-1]==c[-1],events,flush=True)
        if c[-1]!=truth:
            print('reject',seed)
            return
    assert len(seen)==10
    print('selected controls passed')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
