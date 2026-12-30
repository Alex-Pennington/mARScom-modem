# SPDX-License-Identifier: GPL-3.0-or-later
"""Strict unanimity over omission winners. Observer only."""
from unittest.mock import patch
import worst604al as panel
from worst604al import sys,Path,pack,contrast


def rank(old,base,parts,cv,ref):
    assert set(parts)==set(cv)|{old} and ref in parts
    scores = {w:contrast(parts[old],parts[w],v-base)[1] for w,v in cv.items()}
    scores[old] = [0.]*4
    best = []
    ranks = []
    for j in range(4):
        peak = max(row[j] for row in scores.values())
        best.append({w for w,row in scores.items() if row[j]==peak})
        ranks.append(1+sum(row[j]>scores[ref][j] for row in scores.values()))
    leaders = set.union(*best)
    chosen = next(iter(leaders)) if len(leaders)==1 else old
    return chosen,list(map(len,best)),len(leaders),ranks


def inspect(log,i,j,arm,truth):
    positions = [x.split()[2] for x in log if x.startswith(f'Index {i} ')]
    assert len(positions)==arm[4]
    def fields(tag):
        return [x.split()[3:] for x in log if x.startswith(f'{tag} {i} {positions[j]} ')]
    raw, = fields('Trial')
    old = int(raw[0])
    assert old==pack(arm[-1],j)
    (b,), = fields('BaseCV')
    cv = {int(w):float.fromhex(v) for w,v in fields('CV')}
    parts = {}
    for w,*row in fields('Parts'):
        p = list(map(float.fromhex,row))
        assert parts.setdefault(int(w),p)==p
    assert len(cv)==1536 and len(fields('Parts'))==1537
    ref = pack(truth,j)
    win,sizes,n,ranks = rank(old,float.fromhex(b),parts,cv,ref)
    print(i,j,sizes,n,ranks,(old^ref).bit_count(),(win^ref).bit_count(),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with patch.object(panel,'audit',inspect):
        panel.report(Path(sys.argv[1]).resolve())
