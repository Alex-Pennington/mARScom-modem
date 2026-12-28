"""Training-only cutoffs, selected before reading the fresh rows."""
import sys
from check683 import features, read, require


def flags(u):
    _,peak,_,floor,_,cost,*_ = features(u)
    return peak>=5, floor<=950, cost<=248


def score(path):
    rows = read(path)
    require(len(rows)==17,'coverage')
    for label,part in [('training',rows[:6]),('sparse',rows[6:8]),('fresh',rows[8:])]:
        totals = {}
        for r in part:
            b = r['blocks'][7]
            key = ('pass' if b['passed'] else 'reject')+('-wrong' if b['wrong'] else '-exact')
            t = totals.setdefault(key,[0,0,0,0])
            t[0] += 1
            for i,v in enumerate(flags(b['signed']),1):
                t[i] += v
        print(label,totals)


if __name__=='__main__':
    score(sys.argv[1])
