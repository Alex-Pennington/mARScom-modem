# SPDX-License-Identifier: GPL-3.0-or-later
"""Count paths strictly ahead of a known word within its own start.
Diagnostic only. Also measure the effect of injecting truth for scoring."""
import numpy as np
from list514 import outputs,paths,digits
from vote520 import capture,inputs,read,terms,reductions,payloads,shift,offsets,rank
from split520 import fresh
from rank519 import native_scores
from types import SimpleNamespace


def count(bits,soft):
    # For fixed initial and final states, enumerate the two halves
    # separately and join only paths with the same state at step 20.
    L = soft[np.arange(80)*11%80].reshape(40,2)
    start = int(bits[-6:] @ (1<<np.arange(5,-1,-1)))
    signs = 1-2*np.array(outputs(np.arange(128)))
    branch = L@signs
    reg = sum(np.roll(bits,k)<<k for k in range(7))
    target = branch[np.arange(40),reg].sum()
    def half(reverse):
        state = np.array([start])
        cost = np.zeros(1)
        for j in (range(39,19,-1) if reverse else range(20)):
            if reverse:
                step = state[:,None]+[0,64]
                state = (step>>1).ravel()
            else:
                step = 2*state[:,None]+[0,1]
                state = (step&63).ravel()
            cost = (cost[:,None]+branch[j,step]).ravel()
        assert np.all(np.bincount(state)==16384)
        return np.sort(cost[np.argsort(state,kind='stable')].reshape(64,-1),axis=1)
    left,right = half(False),half(True)
    def ahead(delta):
        return sum(len(b)*len(a)-np.searchsorted(b,target+delta-a,side='right').sum()
                   for a,b in zip(left,right))
    eps = 1e-11*np.abs(soft).sum()
    n = ahead(eps)
    assert ahead(-eps)==n+1
    return int(n)+1


def inspect(t,i):
    z,adj = capture(t,i)
    v = inputs(z)
    bits,soft,corr,used = read(t,i)
    truth = np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    stock = digits(bits)[1]
    assert np.array_equal(stock,v.d[z.ini])
    seen = set()
    for label,s in zip(('first','refined'),soft):
        q = s.reshape(40,2) @ np.array([[1,1,-1,-1],[1,-1,1,-1]])/2
        words,ds,scores = paths(q,24)
        seen.update(r.tobytes() for r in ds.astype('u1'))
        where = count(truth,s)
        correct = np.flatnonzero((words==truth).all(1))
        if where<=24:
            assert correct.item()%24+1==where
        else:
            assert not len(correct)
        assert count(words[scores.argmax()],s)==1
        print(t[2],i,label,where,flush=True)
    assert seen==set(row.tobytes() for row in v.d[:-1].astype('u1'))
    # Keep the counterfactual separate from the candidate selector.
    x = SimpleNamespace(**vars(v))
    x.d = np.vstack([z.d,np.zeros_like(z.d[:1])])
    x.N += 1
    bank = shift(x)
    def compare(score):
        return int((score[:-1]>score[-1]+1e-11).sum())+1,round(float(score[-1]-score[:-1].max()),7)
    rows = [compare(rank(x,bank(k),lambda y:y)[0]) for k in offsets(x,adj,bank)[1:]]
    diff,omit = reductions(terms(corr,used,stock,z.d[-1])[-1])
    print('original',len(seen),'closest',int(z.errors[:-1].min()),'truth raw',rows,
          'native',compare(native_scores(corr,used,z.d)),'over stock',
          round(float(diff),7),omit.min(1).round(7).tolist(),flush=True)


if __name__=='__main__':
    inspect(*fresh[0])
    inspect((5152585,5151157,5153008,2.9,6,7),7)
