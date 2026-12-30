# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the two ARM-origin missing pairs whose common prefix lost exactness."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from fragment603ah import compare,image,MANIFEST,score,run,json,fixture
from draw603 import reduced


def targets(root):
    files = image(root,MANIFEST)
    for i in range(648):
        for row in json.loads(files[f'39-arm64/results/batch-{i:04d}.json'])[2]:
            t,truth,(a,p) = row
            if score(row)!='MMM' or a[2:4]!=p[2:4] or a[-1]==p[-1]:
                continue
            delta = compare(truth,a[-1],p[-1])
            if not delta['old'] and delta['new']:
                assert truth==fixture(t[0])
                yield reduced(row)


def report(root,exe):
    rows = list(targets(root))
    assert len(rows)==2
    for t,truth,pair in rows:
        with TemporaryDirectory() as tmp:
            _,(_,ref,(a,p,c)),log = run(t[:-1]+[t[-1]+'2'],1,Path(tmp)/'wave',exe=exe)
        assert truth==ref and [a,p]==pair
        assert a[2:4]==p[2:4]==[0,-1]
        n = len(truth)
        print(t[0],'payload',n//2,'trial endpoint',c[2:4],flush=True)
        for label,r in zip(('stock','veto','trial'),(a,p,c)):
            s = r[-1]
            m = min(n,len(s))
            assert m and len(s)%2==0
            wrong = [j//40 for j,(x,y) in enumerate(zip(
                f'{int(truth[:m],16):0{4*m}b}',f'{int(s[:m],16):0{4*m}b}')) if x!=y]
            marker = bytes.fromhex(s[n:n+8])
            delta = sum((x^y).bit_count() for x,y in zip(marker,bytes.fromhex('4b65a5b2')))
            print(label,'id',r[:2],'bytes',len(s)//2,'wrong',len(wrong),
                  'blocks',sorted(set(wrong)),'marker bytes/errors',len(marker),delta)
        print('trial same stock/veto',c[-1]==a[-1],c[-1]==p[-1],
              [l for l in log if l.startswith(('Union603 ','Replace603 '))],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]),Path(sys.argv[2]).resolve())
