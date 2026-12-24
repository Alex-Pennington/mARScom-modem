# SPDX-License-Identifier: GPL-3.0-or-later
"""Marginalize the other Walsh bit with held-out noise scaling.
Keep the original two lists and append unique soft alternatives."""
from copy import copy
import numpy as np
from pairs521 import generated, projection, targets, read, capture, count, payloads, digits
from vote520 import inputs, panel, rankings, binary
from rank519 import native_scores
from guard520 import select


def temperature(native):
    # A common approximate complex variance across active fingers.
    # Exclude the first-pass selected bin at each training interval.
    bits,_,corr,used = native
    chosen = digits(bits)[0]
    keep = used[:,:,None] & (np.arange(4)!=chosen[:,None,None])
    power = abs(corr)**2
    scale = np.array([np.median(power[keep & (np.arange(40)!=i)[:,None,None]])
                      for i in range(40)])/(2*np.log(2))
    assert np.all(np.isfinite(scale)) and np.all(scale>0)
    return scale


def marginal(scores,scale):
    a,b,c,d = (scores/scale[:,None]).T
    high = np.logaddexp(a,b)-np.logaddexp(c,d)
    low = np.logaddexp(a,c)-np.logaddexp(b,d)
    # Work in original correlation units so only the companion-bit
    # approximation changes, not the interval weight.
    return np.stack([high,low],axis=1)*scale[:,None]


def extend(v,ll):
    _,candidate,_ = generated(ll)
    union = np.vstack([v.d[:-1],candidate])
    _,idx = np.unique(union,axis=0,return_index=True)
    out = copy(v)
    out.d = np.vstack([union[np.sort(idx)],v.d[-1:]])
    out.N = len(idx)
    assert np.array_equal(out.d[:v.N],v.d[:-1])
    return out


def score_truth(v,adj,native,exact):
    # Reference only for retrospective labels.
    scores = [*rankings(v,adj),native_scores(*native[2:],v.d[:-1])]
    where = np.flatnonzero((v.d[:-1]==exact).all(1))
    winners = [row.argmax() for row in scores]
    delta = (binary(v.d[winners])!=binary(exact[None])).sum(1)
    errors = (payloads(v.d[winners])!=payloads(exact[None])).sum(1)
    ranks = [1+int((row>row[where.item()]).sum()) for row in scores] if len(where) else []
    return ranks,delta.tolist(),errors.tolist()


def audit(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    scores,_ = projection(native)
    scale = temperature(native)
    ll = marginal(scores,scale)
    # Verify against direct sums after a common origin shift.
    p = np.exp((scores-scores.max(1,keepdims=True))/scale[:,None])
    a,b,c,d = p.T
    check = np.stack([(a+b)/(c+d),(a+c)/(b+d)],axis=1)
    np.testing.assert_allclose(ll,np.log(check)*scale[:,None],atol=1e-10,rtol=1e-10)
    v = inputs(z)
    changed = extend(v,ll)
    word,label = select(changed,adj,native)
    exact = z.d[-1]
    ref = payloads(exact[None])[0]
    truth = np.roll(ref.astype(int),-6)
    # guard520 returns the rejected word for its comparator arm too.
    if label!='accept':
        errors = int(z.errors[z.ini])
    else:
        errors = (int(word,16)^int(np.packbits(ref).tobytes().hex(),16)).bit_count()
    ranks = [count(truth,marginal(scores,f*scale).ravel()) for f in (.5,1,2)]
    print(t[0],t[2],i,'additional',changed.N-v.N,'within',ranks,'stock',int(z.errors[z.ini]),
          'extended',label,errors,'rank/coded/payload',score_truth(changed,adj,native,exact),
          flush=True)


if __name__=='__main__':
    for t,i in [*targets,*(x for x in panel if x not in targets)]:
        audit(t,i)
