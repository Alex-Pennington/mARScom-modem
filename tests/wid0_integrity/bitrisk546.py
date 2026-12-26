# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline Hamming-risk comparison. No receiver edit.
Marginalize over every closed path under a bit-additive surrogate.
Use preceding agreed frequency and a guarded common-gain fit.
Reject on any delivered sign miss, split direction or timing reversal.
"""
from functools import lru_cache
from scipy.special import logsumexp
from transfer546 import pairs, bits, digits, np, root, stock
from list514 import outputs
from previous544 import (passes, shifted, profile, matrix, times, BANDS,
                         estimate, passband533)
from weight544 import whitening


def posterior(ll):
    """ll[t,k] = log weight of coded 0 minus log weight of coded 1."""
    states = np.arange(64)
    reg = 2*states[:,None]+np.arange(2)
    dest = reg%64
    penalties = np.stack(outputs(reg),axis=-1)
    metric = -np.einsum('tk,sbk->tsb',ll,penalties)
    pred = (states[:,None]>>1)+np.array([0,32])
    diagonal = np.where(np.eye(64),0.,-np.inf)
    # Rows index starting state. The terminal boundary forces closure.
    alpha = [diagonal]
    for m in metric:
        scores = alpha[-1][:,pred]+m[pred,(states%2)[:,None]]
        alpha.append(np.logaddexp(scores[:,:,0],scores[:,:,1]))
    logz = logsumexp(alpha[-1].diagonal())
    beta = diagonal
    probabilities = np.empty(len(ll))
    for j in reversed(range(len(ll))):
        suffix = beta[:,dest]+metric[j]
        mass = logsumexp(alpha[j][:,:,None]+suffix,axis=(0,1))
        np.testing.assert_allclose(np.logaddexp(*mass),logz,atol=1e-9,rtol=0)
        probabilities[j] = np.exp(mass[1]-logz)
        beta = np.logaddexp(suffix[:,:,0],suffix[:,:,1])
    return probabilities


def marginals(scores):
    a,b,c,d = scores.T
    high = np.logaddexp(a,b)-np.logaddexp(c,d)
    low = np.logaddexp(a,c)-np.logaddexp(b,d)
    ll = np.stack((high,low),axis=1).ravel()
    return posterior(ll[np.arange(80)*11%80].reshape(40,2))


def validate():
    rng = np.random.default_rng(5460000)
    for n in [7,9,12]:
        words = (np.arange(1<<n)[:,None]>>np.arange(n))&1
        reg = sum(np.roll(words,k,axis=1)<<k for k in range(7))
        ll = rng.normal(size=(n,2))
        logp = -np.einsum('wtk,tk->w',np.stack(outputs(reg),axis=-1),ll)
        target = np.exp(logp-logsumexp(logp))@words
        np.testing.assert_allclose(posterior(ll),target,atol=1e-11,rtol=0)
    np.testing.assert_allclose(marginals(np.zeros((40,4))),.5,atol=1e-11)
    for w in rng.integers(2,size=(4,40)):
        score = np.eye(4)[digits(w[None])[0]]*10
        np.testing.assert_array_equal(marginals(score)>.5,w)


def models(p):
    r = passband533.read(p.seed)
    b,_,lag,_,_ = estimate(r)[-1]
    assert BANDS[b]==(450,2550)
    earlier = passes(p.seed,p.block-1,root,'stock')
    assert len(set(earlier))==1
    prev = stock.grid(p.seed,p.block-1,root,'stock')
    model = shifted(prev,BANDS[b],r.frequency,lag,0)
    hz,_,_ = profile(matrix(model,earlier[0]),prev.y[1],times(prev),2,np.arange(-24,25)/8)
    assert abs(hz)<3
    rot = np.exp(-2j*np.pi*hz*times(p.z)*1280/4800)
    for offset in (0,-1,1):
        z = shifted(p.z,BANDS[b],r.frequency,lag,offset)
        yield z,z.y[offset+1]*rot,r.frequency+hz


def scores(p,z,y,f,side,*,test_side="opposite"):
    # For a split, fit on the other parity only. Also omit the entire
    # tested Walsh interval plus its guard from the training rows.
    k = z.start+np.arange(len(y))
    frame = k//64
    t = times(z)
    common = z.bank.mean(1).sum(0).T
    a = np.column_stack((common,common*t[:,None],y))
    train = np.ones(len(y),bool) if side is None else (p.segment%2==side)&p.interior
    if test_side=="opposite":
        test_side = None if side is None else 1-side
    test = np.ones(len(y),bool) if test_side is None else p.segment%2==test_side
    @lru_cache(maxsize=None)
    def white(count):
        return whitening(count,f,.001)
    def spans(mask):
        # Split at omitted samples and Walsh boundaries.
        idx = np.flatnonzero(mask)
        if idx.size:
            for part in np.split(idx,np.flatnonzero((np.diff(idx)>1)|(np.diff(frame[idx])>0))+1):
                yield part
    result = np.zeros((40,4))
    for j in range(40):
        take = test&(frame==j)
        if not take.any():
            continue
        use = train&((k<64*j-z.guard)|(k>=64*(j+1)+z.guard))
        design = np.vstack([white(len(q))@a[q] for q in spans(use)])
        g,err,rank,_ = np.linalg.lstsq(design[:,:4],design[:,4],rcond=None)
        assert rank==4
        variance = err.item()/(len(design)-4)
        for q in spans(take):
            gain = g[:2]+g[2:]*t[q,None]
            bank = z.bank[j][:,:,q].transpose(0,2,1)
            x = common[q]+bank-bank.mean(0)
            residual = y[q]-(x*gain).sum(2)
            result[j] -= (abs(white(len(q))@residual.T)**2).sum(0)/variance
    return result


def run():
    validate()
    for p in pairs():
        result = []
        for z,y,f in models(p):
            row = []
            for side in (None,0,1):
                q = scores(p,z,y,f,side)
                probs = marginals(q)
                # Expected errors before minus expected errors after.
                row.append((bits(p.before)-bits(p.after))@(1-2*probs))
            result.append(row)
        print(p.seed,p.errors(),'center/early/late by all/even trained/odd trained',
              np.round(result,5),flush=True)


if __name__=='__main__':
    run()
