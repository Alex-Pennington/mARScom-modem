"""Locate residual errors relative to saturation on the two frozen fits."""
from pathlib import Path
import sys
import json
import numpy as np
from hold724 import CASES, LABELS
import check719 as check
from path715 import trace, points, nearest


def records(q,path,cases=CASES,labels=LABELS):
    check.CASES, check.LABELS = cases,labels
    rows = [json.loads(s) for s in path.read_text().splitlines()]
    nonclean = {(r['seed'],r['label']) for r in rows if not r['whole']['clean']}
    for e, key, y, native, ref, n in check.checked(q,path,nonclean=nonclean):
        assert 'bad_bits' in e or 7190101 <= key[0] <= 7190103  # Original exact-reference captures
        z = np.asarray(e['shadow']).reshape(3,256,2)[0]
        yield key, y, z[:,0]+1j*z[:,1], native, ref, n


def audit(q,path):
    totals = np.zeros(6,dtype=int)
    for key,y,z,native,ref,n in records(q,path):
        a,g = trace(q,y)
        b,h = trace(q,z)
        out = nearest(q,(a+2*b)/3)
        hit = (g==.5)|(h==.5)
        bad = np.flatnonzero(out[:n]!=ref[:n])
        flags = np.flatnonzero(hit)
        totals += [len(bad), hit[bad].sum(),len(bad)>0 and not hit.any(),
                   not len(bad) and hit.any(), (g[bad]==.5).sum(), (h[bad]==.5).sum()]
        if not hit.any() and not len(bad):
            continue
        print(key,len(flags),flags[:1],flags[-1:], 'errors',bad, 'outside',bad[~hit[bad]])
        for j in bad[~hit[bad]]:
            print('off floor',key,j,ref[j],native[j],g[j],h[j],
                  nearest(q,np.array([y[j],z[j],a[j],b[j],(a[j]+2*b[j])/3])))
    print(totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])),Path(sys.argv[2]))
