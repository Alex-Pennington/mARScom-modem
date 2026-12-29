"""Truth-only bounds on one real mixing coefficient. No labels enter the blind trial."""
from pathlib import Path
import sys
import numpy as np
import check719 as check
from blend722 import NONCLEAN, INPUTS, points, trace, nearest


def audit(q, paths):
    limits = {}
    for (check.CASES, check.LABELS), path in zip(INPUTS, paths, strict=True):
        for e, (seed, label), y, native, ref, n in check.checked(q, path, nonclean=NONCLEAN):
            group = 'stress' if label=='00' else 'main'
            state = limits.setdefault(group, [0., 1., None, None, 0, []])
            a = trace(q, y)[0][:n]
            z = np.asarray(e['shadow']).reshape(3, 256, 2)[0]
            b = trace(q, z[:, 0]+1j*z[:, 1])[0][:n]
            # |a+w(b-a)-r|² - |a+w(b-a)-p|² <= 0, for every rival p.
            r = q[ref[:n], None]
            intercept = abs(a[:,None]-r)**2-abs(a[:,None]-q)**2
            slope = 2*((b-a)[:,None]*(q-r).conj()).real
            cut = np.divide(-intercept,slope,out=np.zeros_like(slope),where=slope!=0)
            lo = np.maximum(0, np.max(np.where(slope<0,cut,-np.inf),axis=1))
            hi = np.minimum(1, np.min(np.where(slope>0,cut,np.inf),axis=1))
            valid = (lo<hi) & ~((slope==0) & (intercept>0)).any(axis=1)
            assert (lo[~valid] > hi[~valid]+1e-10).all()
            mid = (lo+hi)/2
            assert np.array_equal(nearest(q,(a+(b-a)*mid)[valid]),ref[:n][valid])
            state[4] += int((~valid).sum())
            if not valid.all():
                print('impossible',seed,label,np.flatnonzero(~valid)[:8])
            jl, jh = lo.argmax(), hi.argmin()
            if lo[jl]>state[0]:
                state[0],state[2] = lo[jl], (seed,label,int(jl))
            if hi[jh]<state[1]:
                state[1],state[3] = hi[jh], (seed,label,int(jh))
            state[5].append((a,b,ref[:n]))
    for group,(lo,hi,left,right,count,rows) in limits.items():
        print(group, float(lo),float(hi),left,right,count)
        if lo < hi and not count:
            for weight in (0.5, 2/3, 1.):
                errors = [int((nearest(q,a+(b-a)*weight)!=r).sum()) for a,b,r in rows]
                print('weight',weight,len(rows),sum(x>0 for x in errors),sum(errors))
            for a,b,r in rows:
                assert np.array_equal(nearest(q,a+(b-a)*(lo+hi)/2),r)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])),map(Path,sys.argv[2:]))
