# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional exact-channel pair diagnostics on receiver sample subsets.
Compare unweighted and loaded (.001) scores. Restrict covariance before
factoring. Use the white-input adjoint to integrate over fresh Gaussian noise.
Only use observed words and fade as fixed alternatives in this calculation.
"""
from scipy.special import ndtr
from scipy.linalg import solveh_banded
from cov538 import response, covariance, band, real, factor, solve
from geometry546 import replay, prepare, generate, sample, pairs, np

LOAD = .001


def subset(a,idx):
    # Principal submatrix in interleaved real and imaginary order.
    k = (2*idx[:,None]+np.arange(2)).ravel()
    b = np.zeros((min(len(a),len(k)),len(k)),order='F')
    for d in range(len(b)):
        low = k[:len(k)-d]
        delta = k[d:]-low
        use = delta<len(a)
        b[d,:len(low)][use] = a[delta[use],low[use]]
    return b


def adjoint(v,idx,t,kernel,n):
    # Each complex sample uses real white noise at floor(t) - [-33,512].
    x = np.zeros(n)
    start = np.floor(t[idx]).astype(int)+33
    for j,h in enumerate((kernel.real,kernel.imag)):
        impulses = np.zeros(n)
        impulses[start] = v[j::2]
        x += np.convolve(impulses,h[::-1])[len(h)-1:len(h)-1+n]
    return x


def evaluate(b,raw,kernel,t,idx,g,y,sd,undo,noise,load,check):
    values = real(np.vstack([g,y])[:,idx],undo[idx])
    truth,a,c,obs = values
    delta = c-a
    ch = factor(b,load)
    v = solve(ch,solve(ch,delta[None]),True)[0]
    if check and load is not None:
        reg = b.copy()
        reg[0] += load*b[0].mean()
        np.testing.assert_allclose(v,solveh_banded(reg,delta,lower=True),rtol=1e-7,atol=1e-7)
    slope = adjoint(v,idx,t,kernel,len(raw))
    mean = (truth-(a+c)/2)@v
    observed = (obs-(a+c)/2)@v
    sigma = sd*np.linalg.norm(slope)
    np.testing.assert_allclose(observed,mean+raw@slope,atol=1e-8,rtol=1e-8)
    if check:
        direct = real(noise[:,idx],undo[idx])@v
        np.testing.assert_allclose(direct,check[0][:,:len(raw)]@slope,atol=1e-8,rtol=1e-8)
    return np.array([mean,observed])/sigma


def audit(p,number):
    _,raw,sd,grids,f,coords = replay(p)
    seeds = range(5461001+10*number,5461005+10*number)
    unit,filtered = generate(['impulse',*seeds])
    out = []
    for j in [1,0,2]:
        y = p.z.y[j]
        kernel,undo,t = response(filtered[0],coords[j,0],f,len(y))
        np.testing.assert_allclose(t,coords[j],atol=1e-9,rtol=0)
        a = band(covariance(kernel),len(y))
        masks = [np.ones_like(p.different),p.different,
                 *((p.segment%2!=s)&p.different for s in (0,1))]
        noise = np.stack([sample(w,f,t) for w in filtered[1:]])
        results = []
        for q,mask in enumerate(masks):
            idx = np.flatnonzero(mask)
            b = a if not q else subset(a,idx)
            check = [unit[1:]] if j==1 else []
            results.append([evaluate(b,raw,kernel,t,idx,grids[:,j],y,sd,undo,noise,load,check)
                            for load in (None,LOAD)])
        out.append(results)
    direction = np.sign(np.subtract(*p.errors()))
    v = np.array(out)*direction
    assert np.isfinite(v).all()
    for mode in (0,1):
        d = v[:,:,mode]
        print(p.seed,mode,'center clean and observed in SD, positive for fewer errors',
              np.round(d[0].T,3),'fresh wrong-sign probability',np.round(ndtr(-d[0,:,0]),5),
              'worst observed over timing',np.round(d[:,:,1].min(0),3),flush=True)


if __name__=='__main__':
    prepare()
    for number,p in enumerate(pairs()):
        audit(p,number)
