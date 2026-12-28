"""Certify intersecting class hulls, with exact arithmetic on logged features."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

# Supports found by LP on 4/0 rows in the documented saved order.
# Per feature set each row occurs at most once. No optimizer needed to verify.
SETS2 = [
    [46, 66, 71, 107],
    [33, 65, 75, 118],
    [12, 30, 86, 109],
    [78, 97, 106, 110],
    [108, 112, 115, 125],
    [27, 111, 114, 124],
    [7, 72, 77, 92],
    [19, 38, 74, 87],
    [16, 76, 105, 113],
    [0, 26, 88, 104],
    [4, 32, 51, 119],
    [17, 41, 64, 116],
    [6, 13, 58, 81],
    [1, 36, 59, 120],
    [5, 43, 50, 84],
    [15, 80, 89, 96],
]
SETS12 = [
    [7, 10, 13, 40, 46, 60, 62, 84, 86, 104, 105, 109, 110, 111],
    [8, 23, 34, 41, 43, 63, 71, 74, 77, 83, 87, 107, 112, 115],
    [17, 21, 22, 33, 35, 44, 50, 51, 65, 72, 75, 93, 106, 120],
    [19, 20, 25, 28, 29, 45, 53, 55, 81, 96, 108, 117, 118, 122],
]


def certify(rows,groups,indices):
    used = set()
    for group in groups:
        assert len(set(group))==len(group)==len(indices)+2 and used.isdisjoint(group)
        used.update(group)
        # A convex combination from each label with identical coordinates.
        cols = []
        for i in group:
            row = rows[i]
            y = int(row[3])
            cols.append([Fraction(y),Fraction(1-y)]+[(2*y-1)*Fraction(row[j]) for j in indices])
        rhs = [1,1]+[0]*len(indices)
        aug = [list(r)+[b] for r,b in zip(zip(*cols),rhs)]
        for j in range(len(group)):
            k = next(k for k in range(j,len(group)) if aug[k][j])
            aug[j],aug[k] = aug[k],aug[j]
            aug[j] = [x/aug[j][j] for x in aug[j]]
            for k in range(len(group)):
                if k!=j:
                    aug[k] = [a-aug[k][j]*b for a,b in zip(aug[k],aug[j])]
        weights = [r[-1] for r in aug]
        assert min(weights)>0
        assert [sum(a*b for a,b in zip(r,weights)) for r in zip(*cols)]==rhs
    print(len(indices),'coordinates, at least',len(groups),'classification errors')


def audit(old,new):
    keys,rows = set(),[]
    for path in (old,new):
        counts = Counter()
        for line in path.read_text().splitlines():
            r = line.split()
            if path==new:
                a,b,*r = r
                assert r[0] in ('7010101','7010102')
                assert (int(a),int(b))==((685,0) if r[1].startswith('sustained') else (0,685))
                assert int(r[3])==int(a=='0')
            elif r[2]=='4/0':
                rows.append(r)
            key = tuple(r[:2])
            assert key not in keys and len(r)==19 and r[2] in ('4/0','0/4')
            keys.add(key)
            assert int(r[-1])==(r[2]=='4/0' and float(r[4])<.05)
            counts[int(r[3]),int(r[-1])] += 1
        print(sum(counts.values()),sorted(counts.items()))
    assert len(rows)==126 and len(keys)==184
    certify(rows,SETS2,range(4,6))
    certify(rows,SETS12,range(6,18))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path,sys.argv[1:]))
