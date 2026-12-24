# SPDX-License-Identifier: GPL-3.0-or-later
"""Matched synthetic bursts. Force the same scoring rule for all list sources.
Donor lists are diagnostic and would require a second observation."""
from copy import copy
import numpy as np
from pairs521 import capture,payloads
from predict517 import inputs,shift,offsets,rank,words,modes

groups = [
    [((5152585,5151157,n,3,6,7),7) for n in (5153008,5156006,5203007,5203008)],
    [((5182388,5181429,n,2,8,8),8) for n in (5183005,5196006)]
]


def fixed(v,A,p):
    # Same three complex modes, frozen penalty from receiver's own list.
    h = words(v)[:-1]
    y = v.y[1]
    templates = [A*g for g in modes(v)]
    gram = np.empty((len(h),3,3),complex)
    for a,D in enumerate(templates):
        for b in range(a+1):
            entry = ((h@(D.conj()@templates[b].T))*h).sum(1)
            gram[:,a,b] = entry
            gram[:,b,a] = entry.conj()
    rhs = np.stack([h@(D.conj()@y) for D in templates],axis=1)
    fit = np.linalg.solve(gram+p*np.eye(3),rhs[:,:,None])[:,:,0]
    return (rhs.conj()*fit).sum(1).real/np.vdot(y,y).real


def compare(group):
    grids = [capture(t,i) for t,i in group]
    z0 = grids[0][0]
    for (t,i),(z,_) in zip(group,grids):
        assert (t[:2],t[3],i)==(group[0][0][:2],group[0][0][3],group[0][1])
        assert np.array_equal(z.d[-1],z0.d[-1])
    union,ids = np.unique(np.vstack([z.d[:-1] for z,_ in grids]),axis=0,return_inverse=True)
    ids = np.split(ids.ravel(),np.cumsum([z.N for z,_ in grids])[:-1])
    truth = np.flatnonzero((union==z0.d[-1]).all(1)).item()
    assert all(truth in row for row in ids)
    bits = payloads(union)
    errors = (bits!=bits[truth]).sum(1)
    print('seeds',[t[2] for t,_ in group],'N',len(union),'overlap',
          [[len(np.intersect1d(a,b)) for b in ids] for a in ids],flush=True)
    for index,(z,adj) in enumerate(grids):
        v = inputs(z)
        expanded = copy(v)
        expanded.N = len(union)
        expanded.d = np.vstack([union,v.d[-1:]])
        bank = shift(v)
        others = np.unique(np.concatenate([b for k,b in enumerate(ids) if k!=index]))
        for timing,k in zip(('mid','prev'),offsets(v,adj,bank)[1:]):
            A = bank(k)
            original,_,p = rank(v,A,lambda x:x)
            score = fixed(expanded,A,p)
            np.testing.assert_allclose(score[ids[index]],original,atol=1e-10,rtol=0)
            def report(row):
                return (1+int((score[row]>score[truth]).sum()),
                        int(errors[row[score[row].argmax()]]))
            print(group[index][0][2],timing,[report(b) for b in ids],
                  'other',report(others),'union',report(np.arange(len(score))),flush=True)


if __name__=='__main__':
    for group in groups:
        compare(group)
