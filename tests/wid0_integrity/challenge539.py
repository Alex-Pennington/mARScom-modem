# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline falsification on other archived disputed blocks. No parser edits.
Fail on any incorrect consensus. Require at least one accepted word.
These archives are separate from radius choice, but previously studied.
"""
from union539 import (np, ROOT, grid, read, estimate, BANDS, shifted, patch,
                      project532, paths, block, losses, word, unpack)

CASES = [(5300401,(1,)),(5302203,(2,)),(5310204,(3,)),(5350502,(1,)),
         (5350503,(5,)),(5360503,(0,2,4)),(5370504,(8,9)),
         (5370505,(1,2)),(5370506,(2,3)),(5390501,(0,1))]


def decision(z,base,band,d,f):
    assert z.lag and len(set(base))>1
    banks = [shifted(z,band,f,d,j-1) for j in range(3)]
    with patch.object(project532,'paths',lambda q,n:paths(q,2)):
        lists = [project532.project(m,j)[0] for j,m in enumerate(banks)]
        lists.extend(project532.project(z,j)[0] for j in range(3))
    words = np.unique(np.concatenate(lists+[np.array(base)]))
    values = [losses(m,words,radius) for m in (z,banks[1]) for radius in (3,5)]
    best = [v.sum(1).argmin() for v in values]
    if len(set(best))>1:
        return words,None,'disagreement'
    k = best[0]
    for v in values:
        delta = np.delete(v,k,axis=0)-v[k]
        if np.min(delta.sum(1)-np.maximum(0,delta.max(1)))<=1e-7:
            return words,None,'fragile'
    return words,int(words[k]),'accepted'


if __name__=='__main__':
    counts = [0,0,0]
    for s,indices in CASES:
        r = read(s)
        b,_,d,_,_ = estimate(r)[-1]
        for i in indices:
            z = grid(s,i,ROOT,'stock')
            base = block(s,i)[1]
            words,pick,why = decision(z,base,BANDS[b],d,r.frequency)
            truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
            counts[0] += 1
            counts[1] += int(pick is not None)
            counts[2] += int(pick is not None and pick!=truth)
            print(s,i,why,'present',truth in words,'final errors',int(base[-1]^truth).bit_count(),
                  'chosen errors',None if pick is None else int(pick^truth).bit_count(),flush=True)
    print('tested accepted wrong',counts,'pass',bool(counts[1] and not counts[2]))
