"""Disjoint two-thirds blend and gain-floor diagnostic. No receiver edits."""
import json
from pathlib import Path
import sys
import numpy as np
import check719 as check
import shadow719
from path715 import trace, tally, points, nearest

CASES = [('clean' if k%2 else 'noise', 7230100+k) for k in range(1, 5)]
LABELS = ('full','low','short','85','70','60','55','00')


def audit(q, path):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    nonclean = {(r['seed'],r['label']) for r in records if r['whole']['clean'] is False}
    print('nonclean', sorted(nonclean))
    sums = {}
    for e, key, y, native, ref, n in check.checked(q, path, nonclean=nonclean):
        assert 'bad_bits' in e
        z = np.array(e['shadow']).reshape(3,256,2)[0]
        a, g = trace(q,y)
        b, h = trace(q,z[:,0]+1j*z[:,1])
        out = nearest(q,(a+2*b)/3)
        hits = int(np.sum((g==.5)|(h==.5)))
        bad = np.flatnonzero(out[:n]!=ref[:n])
        before = np.flatnonzero(native[:n]!=ref[:n])
        stats = tally(out,native,ref,n)
        group = 'stress' if key[1]=='00' else 'main'
        row = sums.setdefault(group,np.zeros(13,dtype=int))
        row += [1,not e['exact'],e['errors'],*stats,hits>0,hits>0 and e['exact'],
                len(bad)>0 and not hits,e['clean'] and not e['exact'],e['clean'] and len(bad)>0]
        print(*key,e['clean'],e['errors'],stats[0],hits,min(g),min(h),
              'wrong',len(bad),bad[:6], 'new', np.setdiff1d(bad,before)[:6])
    for k,v in sums.items():
        print(k,v.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check.CASES,check.LABELS = shadow719.CASES,shadow719.LABELS = CASES,LABELS
    if sys.argv[1] == '--check':
        audit(points(Path(sys.argv[2])),Path(sys.argv[3]))
    else:
        shadow719.observe(*(Path(s).resolve() for s in sys.argv[1:]))
