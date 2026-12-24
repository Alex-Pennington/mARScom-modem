# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired post hoc test of timing alignment and gain variation.
Compare identical lists for guard margins. Do not alter parser decisions.
"""
from copy import copy
from compact539 import (np, grid, ROOT, patch, project532, paths, block, fit,
                        matrix, refits, held, fixed, unpack)
from phase537 import shifted, read, estimate, BANDS
from rank535 import quadratic
from map529 import word
from evidence539 import observations


def aligned(s,indices):
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    for i in indices:
        z = grid(s,i,ROOT,'stock')
        native = block(s,i)[1]
        assert z.lag
        banks = [shifted(z,BANDS[b],r.frequency,d,j-1) for j in range(3)]
        sets = []
        with patch.object(project532,'paths',lambda q,n:paths(q,2)):
            for j,m in enumerate(banks):
                sets.append(project532.project(m,j))
            offset = project532.project(banks[1],2)
        words = np.unique(np.concatenate([a[0] for a in sets]+[offset[0],np.array(native)]))
        scores = []
        for j,m in enumerate(banks):
            scores.append(np.column_stack([fixed(m,words,held(m,4))[:,j],
                                           quadratic(m,words)[:,j],refits(m,words,4)[:,j]]))
        truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
        def errors(w):
            return [int(a^truth).bit_count() for a in w]
        print(s,i,'aligned choices',errors([a[2] for a in sets]),'lag',d,
              'late present old/new',truth in offset[0],truth in sets[2][0],
              'aligned winners by timing',[errors(words[v.argmax(0)]) for v in scores],flush=True)
        if truth in words:
            print('truth lead',np.round(1000*np.array([v[words==truth][0]-v[words!=truth].max(0)
                                                        for v in scores]),3),flush=True)
        if s==5390504 and i==2:
            # Use the pilot's actual native-pulse center rival.
            with patch.object(project532,'paths',lambda q,n:paths(q,2)):
                rival = project532.project(z,1)[2]
            assert int(truth^rival).bit_count()==25
            pair = np.array([truth,rival])
            full,crop,clean = observations(s,i,z,pair)
            print('exact full / crop sign, per thousand',np.round(1000*np.array([full[1],crop[1]]),3))
            for name,g in [('native',z),('matched',banks[1])]:
                for width in (96,192,624,1248,2496):
                    u = copy(g)
                    u.step = width
                    assert u.y.shape[1]%width==0
                    a,best = [fit(u,matrix(u,w)) for w in pair]
                    print(name,width,'per timing',np.round(1000*(a-best),3),
                          'max difference',round(1000*(a.max()-best.max()),3),flush=True)


if __name__=='__main__':
    aligned(5390502,(2,3))
    aligned(5390504,(2,3))
    aligned(5350501,(4,5))
    aligned(5370503,(3,4))
