"""I23 first-block paired analysis of gain clipping and agreement near unity."""
import sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from path715 import trace, points, nearest, tally
from blend722 import INPUTS
from hold723 import CASES as SEEDS723, LABELS as LABELS723
from hold724 import CASES, LABELS
from local724 import records

PANELS = [*INPUTS, (SEEDS723, LABELS723), (CASES, LABELS)]


def gain_path(q, y, floor):
    gains = np.arange(floor,121)/100
    obs = np.min(abs(y[:, None, None]-gains[:, None]*q)**2, axis=2)+.001*(gains-1)**2
    ii = np.arange(len(gains))
    penalty = np.where(abs(ii[:,None]-ii)<=2, 4*((ii[:,None]-ii)*.01)**2, np.inf)
    best = obs[0]
    back = []
    for row in obs[1:]:
        choices = best+penalty
        back.append(choices.argmin(axis=1))
        best = row+choices.min(axis=1)
    path = [best.argmin()]
    for pred in reversed(back):
        path.append(pred[path[-1]])
    g = gains[path[::-1]]
    assert max(abs(np.diff(g))) <= .0200001
    x = y/g
    cost = (abs(y-g*q[nearest(q,x)])**2+.001*(g-1)**2).sum()+4*sum(np.diff(g)**2)
    assert abs(cost-best.min()) < 1e-10
    if floor == 50:
        assert np.array_equal(g, trace(q,y)[1])
    return x,g


def options(q,y,z,floor):
    a,g = gain_path(q,y,floor)
    b,h = gain_path(q,z,floor)
    base = nearest(q,(a+2*b)/3)
    left,right = nearest(q,y),nearest(q,z)
    keep = (left==right) & (np.minimum(g,h)>=.90)
    return base,np.where(keep,left,base),g,h


def panel(q, paths):
    for (seeds, labels), path in zip(PANELS,paths,strict=True):
        yield from records(q,path,seeds,labels)


def audit(q, paths):
    totals = defaultdict(lambda:np.zeros((4,7),dtype=int))
    for key,y,z,native,ref,n in panel(q,paths):
        group = 'zero' if key[1]=='00' else ('724' if key[0]//10000==724 else 'prior')
        pred = []
        for floor in (50,25):
            raw,kept,g,h = options(q,y,z,floor)
            pred.extend([raw,kept])
            if key==(7240104,'30'):
                print('145',floor,g[145],h[145],ref[145],native[145],raw[145],kept[145])
        for row,out in zip(totals[group],pred,strict=True):
            row += [1,int((out[:n]!=ref[:n]).any()),*tally(out,native,ref,n)]
        if any((v[:n]!=ref[:n]).any() for v in pred):
            print(key,'bits',*[tally(v,native,ref,n)[0] for v in pred],
                  'left',np.flatnonzero(pred[-1][:n]!=ref[:n]).tolist()[:12])
    for group,v in totals.items():
        print(group,v.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(points(Path(sys.argv[1])), map(Path,sys.argv[2:]))
