# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross seven list generators with seven observations on one lock.
No truth insertion in any decision. Score the reference separately for
attribution even if absent. A donor is a diagnostic, not a receiver."""
from copy import copy
import numpy as np
from lock523 import bank, natural, seeds, root
from force521 import regenerate
from fold522 import constraints
from donor522 import fixed, inputs, shift, offsets, rank, payloads


def merge(v,rows):
    q=copy(v)
    q.N=len(rows)
    q.d=np.vstack([rows,v.d[-1:]])
    return q


def sets(v,exact,soft):
    for i,(n,ll) in enumerate(zip(seeds,soft)):
        paths=natural(ll)
        u=np.unique(np.vstack(paths),axis=0)
        if i==0:
            np.testing.assert_array_equal(u,np.unique(v.d[:-1],axis=0))
        choices=[u]
        q=merge(v,u)
        for cols in constraints:
            w,_,_=regenerate(q,(None,ll),exact,cols)
            choices.append(w.d[:-1])
        print(n,'sizes',[len(x) for x in choices],flush=True)
        yield choices


def cross(v,A,obs,lists,exact):
    unique,ids=np.unique(np.vstack([*lists,exact[None]]),axis=0,return_inverse=True)
    *indices,reference=np.split(ids.ravel(),np.cumsum([len(d) for d in lists]))
    j=reference.item()
    union=np.unique(np.concatenate(indices))
    q=merge(v,unique)
    bits=payloads(unique)
    errors=(bits!=bits[j]).sum(1)
    above=np.zeros((7,7),int)
    present=np.array([j in group for group in indices])
    size=np.array([len(group) for group in indices])
    answer=[]
    for i,d in enumerate(lists):
        own=merge(v,d)
        own.y=q.y=np.stack([v.y[0],obs[i]])
        original,_,penalty=rank(own,A,lambda x:x)
        score=fixed(q,A,penalty)
        np.testing.assert_allclose(score[indices[i]],original,atol=1e-10,rtol=0)
        assert np.isfinite(score).all()
        def evaluate(group):
            lead=score[group].argmax()
            assert (score[group]==score[group][lead]).sum()==1
            return int(errors[group[lead]])
        for k,group in enumerate(indices):
            above[i,k]=(score[group]>score[j]).sum()
        donors=np.unique(np.concatenate([group for k,group in enumerate(indices) if k!=i]))
        answer.append([evaluate(indices[i]),evaluate(donors),evaluate(union)])
    # Uniformly draw an equal number of wrong competitors without replacement.
    # Expected count above the true score is linear in the sampling fraction.
    counts=size-present.astype(int)
    expected=above*counts.min()/counts
    diagonal=expected.diagonal()
    off=(expected.sum(1)-diagonal)/6
    print('present',present.astype(int).tolist(),'size control',counts.min())
    print('own/other union/all errors',answer)
    print('stronger than reference',above.tolist())
    print('matched own and mean donor counts',diagonal.round(2).tolist(),off.round(2).tolist(),
          'own > all donors',int(np.sum(np.diag(expected)>np.where(np.eye(7),-1,expected).max(1))),
          'own > donor mean',int((diagonal>off).sum()),flush=True)
    return np.asarray(answer),above


if __name__=='__main__':
    z,adj,obs,soft=bank()
    v=inputs(z)
    store=root/'lists.npz'
    if not store.exists():
        groups=list(sets(v,z.d[-1],soft))
        np.savez(store,**{f'c{c}n{n}':a for n,g in enumerate(groups) for c,a in enumerate(g)})
    lookup=shift(v)
    with np.load(store) as data:
        for label,k in zip(('mid','previous'),offsets(v,adj,lookup)[1:]):
            for c,cols in enumerate([[],*constraints]):
                print(label,cols,flush=True)
                outcome,above=cross(v,lookup(k),obs,[data[f'c{c}n{i}'] for i in range(7)],z.d[-1])
                if c:
                    assert above[0,0]+1==dict(mid=[63,78,38,46],previous=[63,70,38,44])[label][c-1]
