# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective upper bound. Contrast exact-label and all-label
list splits at two selected positions on the same observations."""
import numpy as np
from itertools import product
from cross523 import bank,inputs,merge,natural,shift,offsets,rank,fixed,payloads,seeds
from force521 import regenerate


def inspect(i,z,v,adj,obs,soft):
    exact=z.d[-1]
    base=merge(v,np.unique(np.vstack(natural(soft[i])),axis=0))
    base.y=np.stack([v.y[0],obs[i]])
    lookup=shift(v)
    groups=[]
    cols=[27,29]
    for a,b in product(range(4),repeat=2):
        label=exact.copy()
        label[cols]=a,b
        q,hits,_=regenerate(base,(None,soft[i]),label,cols)
        groups.append(q.d[:-1])
        if np.array_equal(label,exact):
            oracle=groups[-1]
            print(seeds[i],'exact pair presence first/refined',hits)
    union=np.unique(np.vstack(groups),axis=0)
    assert len(union)==sum(map(len,groups))
    assert np.all(np.isin(base.d[:-1].copy().view('V'+str(40*union.itemsize)),
                          union.copy().view('V'+str(40*union.itemsize))))
    for label,k in zip(('mid','previous'),offsets(v,adj,lookup)[1:]):
        A=lookup(k)
        _,_,p=rank(base,A,lambda x:x)
        for mode,rows in [('perfect',oracle),('all',union)]:
            q=merge(base,rows)
            values=fixed(q,A,p)
            at=np.flatnonzero((rows==exact).all(1)).item()
            assert (values==values.max()).sum()==1
            bits=payloads(rows)
            print(seeds[i],label,mode,len(rows),1+(values>values[at]).sum(),
                  'winner errors',(bits[values.argmax()]!=bits[at]).sum(),flush=True)


if __name__=='__main__':
    z,adj,obs,soft=bank()
    for i in (2,3):
        inspect(i,z,inputs(z),adj,obs,soft)
