# SPDX-License-Identifier: GPL-3.0-or-later
"""Factor the held-out preamble comparison with fixed timing counterfactuals.
No payload, oracle lags or end marker. Alternative delays are descriptive.
"""
from delay545 import archive, CASES, np, BANDS, passband533 as p
from scipy.interpolate import CubicSpline


def template(r,b,samples):
    response,peak = p.pulse(BANDS[b],r.frequency)
    tx = np.zeros(4*len(r.chips),complex)
    tx[::4] = r.chips
    v = np.convolve(tx,response)
    spline = CubicSpline(np.arange(len(v))-peak,v)
    return lambda lag:spline(samples[None,:]-p.TIMING[:,None]-lag)


def fit(y,train,test,direct,echo=None,clocks=None):
    # Training projection and test loss for each preamble repetition.
    result = []
    for j,col in enumerate(y.T):
        trials = []
        for k,x in enumerate(direct):
            if clocks is not None and k!=clocks[j]:
                continue
            a = x[:,None] if echo is None else np.column_stack((x,echo[k]))
            g,_,rank,_ = np.linalg.lstsq(a[train],col[train],rcond=None)
            assert rank==a.shape[1]
            e = abs(col-a@g)**2
            trials.append((e[train].sum(),e[test].sum(),k))
        result.append(min(trials))
    return np.array(result).T


def run(s,i,seed):
    _,r,fits = archive(s,seed)
    samples = np.arange(104,len(r.signal)-104)
    y = r.signal[samples]
    scale = 1000/np.linalg.norm(y)**2
    fs = [template(r,b,samples) for b in range(len(BANDS))]
    delays = sorted({float(d) for row in fits for d in row[1:3]})
    print(seed,'ordered delays',delays)
    all_gaps = []
    for u,test in enumerate(np.split(np.arange(len(y)),4)):
        b,integer,d,adv,_ = fits[u]
        train = (np.arange(len(y))<test[0]-32)|(np.arange(len(y))>test[-1]+32)
        def loss(b,lag=None,clocks=None):
            return fit(y,train,test,fs[b](0),None if lag is None else fs[b](lag),clocks)
        single = [loss(a) for a in range(len(fs))]
        a = min(range(len(fs)),key=lambda j:single[j][0].sum())
        one = single[a]
        sameband = single[b]
        dual = loss(b,d)
        sameclock = loss(b,None,dual[2])
        fixed = loss(b,d,sameband[2])
        steps = np.array([one[1],sameband[1],sameclock[1],dual[1]])*scale
        change = -np.diff(steps,axis=0)
        np.testing.assert_allclose(change.sum(),adv,rtol=0,atol=1e-9)
        gaps = [(one[1]-loss(b,lag)[1]).sum()*scale for lag in delays]
        all_gaps.append(gaps)
        print(u,'adv',round(adv,4),'same clock as single',round((one[1]-fixed[1]).sum()*scale,4),
              'delay profile',np.round(gaps,4))
        if u==0 and seed==5441002:
            print('bands',a,b,'timing single/dual',p.TIMING[np.array([one[2],dual[2]],int)])
            print('single/dual by repetition',np.round(steps[[0,-1]],5))
            print('band, timing, echo by repetition',np.round(change,5),
                  'sum',np.round(change.sum(1),5))
    print('worst held quarter',np.round(np.min(all_gaps,axis=0),4),flush=True)


if __name__=='__main__':
    for case in CASES:
        run(*case)
