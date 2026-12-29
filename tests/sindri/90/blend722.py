"""Compare equal-weight observations after independent gain fits. Scratch only."""
from pathlib import Path
import sys
import numpy as np
import check719 as check
import shadow719
from path715 import trace, nearest, tally, points

NONCLEAN = {(7220102, 'short'), (7220102, '00')}
OLD = list(check.CASES)
NEW = [('clean' if i%2 else 'noise', 7220100+i) for i in range(1, 5)]
LABELS = ('full', 'low', 'short', '90', '80', '65', '60', '00')
INPUTS = [(OLD, check.LABELS),
          ([(k, s+10000) for k, s in OLD], ('full', 'low', 'short', '90', '80', '70', '60')),
          ([('noise', 7210104)]+NEW, LABELS)]


def audit(q, paths):
    totals = {}
    for (check.CASES, check.LABELS), path in zip(INPUTS, paths, strict=True):
        for e, (seed, label), y, native, ref, n in check.checked(q, path, nonclean=NONCLEAN):
            group = seed//10000, 'stress' if label=='00' else 'main'
            rows = totals.setdefault(group, np.zeros((4, 5), dtype=int))
            z = np.asarray(e['shadow']).reshape(3, 256, 2)
            states = np.vstack((y, z[:, :, 0]+1j*z[:, :, 1]))
            xs, gains = zip(*(trace(q, v) for v in states))
            mix = (xs[0]+xs[1])/2
            outputs = [native]+[nearest(q,v) for v in (xs[0], xs[1], mix)]
            for row, out in zip(rows, outputs, strict=True):
                row += tally(out,native,ref,n)
            if seed in (7190104, 7210104) and not (seed==7190104 and n<256):
                j = 18 if seed == 7210104 else 197
                print('target',seed,label,j,ref[j],nearest(q, states[:, j]),
                      np.array(gains)[:, j], nearest(q,np.array(xs)[:, j]),outputs[-1][j])
            wrong = np.flatnonzero(outputs[-1][:n] != ref[:n])
            if len(wrong) or label!='00' and (native[:n]!=ref[:n]).any():
                print('case',seed,label,len(e['bad_symbols']),len(wrong),wrong[:6])
    for k,v in totals.items():
        print(k,v.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1] == '--check':
        audit(points(Path(sys.argv[2])),map(Path,sys.argv[3:]))
    else:
        shadow719.CASES, shadow719.LABELS = INPUTS[-1]
        shadow719.observe(*(Path(a).resolve() for a in sys.argv[1:]))
