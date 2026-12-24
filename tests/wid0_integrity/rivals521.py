# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute pruning within the reference start to distinct trellis paths.
Check the exact rank independently and audit score differences per bit."""
import numpy as np
from list514 import outputs, digits
from pairs521 import capture,read,projection,maxlog,get_clean,count,payloads,fresh
from vote520 import binary,inputs,rankings


def same_start(truth,ll,width):
    start = int(truth[-6:] @ (1<<np.arange(5,-1,-1)))
    state = np.arange(64)
    pred = (state[:,None]>>1)+np.array([0,32])
    branch = 2*pred+(state[:,None]&1)
    signs = 1-2*np.array(outputs(branch))
    soft = ll.ravel()[np.arange(80)*11%80].reshape(40,2)
    scores = np.full((64,width),-np.inf)
    scores[start,0] = 0
    words = np.zeros_like(scores,dtype=np.int64)
    for j,(a,b) in enumerate(soft):
        local = signs[0]*a+signs[1]*b
        costs = (scores[pred]+local[:,:,None]).reshape(64,-1)
        keep = np.argpartition(costs,width,axis=1)[:,width:]
        scores = np.take_along_axis(costs,keep,axis=1)
        words = np.take_along_axis(words[pred].reshape(64,-1),keep,axis=1)
        words |= ((state&1)<<j)[:,None]
    order = np.argsort(-scores[start])
    bits = (words[start,order,None]>>np.arange(40))&1
    assert np.array_equal(bits[-1],truth)
    assert len(np.unique(words[start]))==width
    return bits,scores[start,order]


def inspect(t,i):
    z,adj = capture(t,i)
    ref = payloads(z.d[[-1]])[0]
    truth = np.roll(ref.astype(int),-6)
    observed,project = projection(read(t,i))
    ll = maxlog(observed)
    clean = maxlog(project(get_clean(t,i)))
    n = count(truth,ll.ravel())
    bits,scores = same_start(truth,ll,n)
    encoded = binary(digits(bits)).astype(int)
    np.testing.assert_allclose((1-2*encoded)@ll.ravel(),scores,atol=1e-10,rtol=1e-11)
    changed = (encoded[:-1]!=encoded[-1]).reshape(-1,40,2)
    sign = (1-2*encoded[-1]).reshape(40,2)
    def better(matrix):
        # Positive means truth is ahead of the comparator.
        return 2*(changed*sign*matrix).sum((1,2))
    np.testing.assert_allclose(better(ll),scores[-1]-scores[:-1],atol=1e-10,rtol=0)
    net = np.abs(ll).sum()
    for name,error in [('coded',changed.sum((1,2))),('payload',(bits[:-1]!=truth).sum(1))]:
        print(name,'min/median/max',error.min(),np.median(error),error.max())
    order = np.argsort(-(changed.any(2)).sum(0))
    print('most disputed',[(int(k),int(changed[:,k].any(1).sum())) for k in order[:6]])
    for k in [38,15,28,23]:
        freq = np.bincount(changed[:,k]@[2,1],minlength=4)
        train = ll.copy()
        train[k] = clean[k]
        total = count(truth,train.ravel())-1
        left = int((better(train)<0).sum())
        print(k,'neither/low/high/both',freq.tolist(),
              'true signed %',np.round(100*sign[k]*np.array([ll[k],clean[k]])/net,4).tolist(),
              'still ahead/new ahead',left,total-left,flush=True)
    winners = rankings(inputs(z),adj).argmax(1)
    assert winners[0]==winners[1]
    for name,idx in [('stock',z.ini),('raw',winners[0]),('closest',z.errors[:-1].argmin())]:
        error = encoded[-1]!=binary(z.d[[idx]])[0]
        print(name,'coded/payload',int(error.sum()),int(z.errors[idx]),
              'diff intervals',np.flatnonzero(error.reshape(40,2).any(1)).tolist())
    for cols in [[15,28,38],[23,28,38]]:
        test = ll.copy()
        test[cols] = clean[cols]
        left = int((better(test)<0).sum())
        total = count(truth,test.ravel())-1
        print(cols,'still ahead/new ahead',left,total-left)


if __name__=='__main__':
    inspect(*fresh[0])
