# SPDX-License-Identifier: GPL-3.0-or-later
"""Preamble-only 2x2 sensitivity, conditional on archived synchronization.
Keep the receiver pulse fixed. Profile one common residual phase slope
per training split for each model. Vary shared versus per-frame timing.
"""
from preamble545 import template, CASES, np, archive, BANDS, p

HZ = np.arange(-24,25)/8


def projected(d,e,y):
    # Direct projection followed by residualized echo, separately per frame.
    a = d/np.linalg.norm(d,axis=1)[:,None]
    b = e-(e*a.conj()).sum(-1)[:,:,None]*a
    b /= np.linalg.norm(b,axis=2)[:,:,None]
    n,t,m = y.shape
    v = y.reshape(n,-1)
    one = abs(a.conj()@v)**2
    two = one+(abs(b.reshape(-1,n).conj()@v)**2).reshape(len(e),len(a),-1)
    return one.reshape(1,len(a),t,m),two.reshape(len(e),len(a),t,m)


def winner(values,lags,shared,profile):
    if shared:
        power = values.sum(3).max(1)
    else:
        power = values.max(1).sum(2)
    if profile:
        k,h = np.unravel_index(power.argmax(),power.shape)
    else:
        h = len(HZ)//2
        k = power[:,h].argmax()
    a = values[k,:,h]
    clocks = np.full(a.shape[1],a.sum(1).argmax()) if shared else a.argmax(0)
    return power[k,h],float(lags[k]),h,clocks


def run(s,i,seed):
    folder,r,base = archive(s,seed)
    rate = np.fromfile(folder/str(s)/f'{s}.pre',count=6)[4]
    samples = np.arange(104,len(r.signal)-104)
    fs = [template(r,b,samples) for b in range(len(BANDS))]
    y = r.signal[samples]
    scale = 1000/np.linalg.norm(y)**2
    z = y[:,None,:]*np.exp(-2j*np.pi*samples[:,None]*rate*HZ/9600)[:,:,None]
    modes = [(a,b) for a in (False,True) for b in (False,True)]
    results = {mode:[] for mode in modes}
    for u,test in enumerate([*np.split(np.arange(len(y)),4),np.array([],int)]):
        mask = np.ones(len(y),bool)
        if len(test):
            mask = (np.arange(len(y))<test[0]-32)|(np.arange(len(y))>test[-1]+32)
        def grid(b,lags):
            x = fs[b](0)[:,mask]
            e = np.stack([fs[b](lag)[:,mask] for lag in lags])
            return projected(x,e,z[mask])
        def held(b,choice):
            power,lag,h,clocks = choice
            total = loss = 0.
            for j,k in enumerate(clocks):
                x = fs[b](0)[k,:,None]
                if lag:
                    x = np.column_stack((x,fs[b](lag)[k]))
                g = np.linalg.lstsq(x[mask],z[mask,h,j],rcond=None)[0]
                total += np.linalg.norm(x[mask]@g)**2
                loss += np.linalg.norm(z[test,h,j]-x[test]@g)**2
            np.testing.assert_allclose(power,total,rtol=1e-10,atol=1e-10)
            return loss
        banks = [grid(b,p.LAGS) for b in range(len(fs))]
        for mode in modes:
            def best(a,lags):
                vals = [winner(bank[a],lags,*mode) for bank in banks]
                b = max(range(len(fs)),key=lambda k:vals[k][0])
                return b,vals[b]
            a,single = best(0,[0])
            b,dual = best(1,p.LAGS)
            d = dual[1]
            ds = np.arange(-4,5)/4+d
            ds = ds[(abs(ds)>=8)&(abs(ds)<=31)]
            refined = winner(grid(b,ds)[1],ds,*mode)
            gain = (held(a,single)-held(b,refined))*scale
            if mode==(False,False):
                np.testing.assert_allclose([b,d,refined[1],gain],base[u][:4],atol=1e-8,rtol=0)
            results[mode].append((b,int(d),refined[1],float(HZ[refined[2]]),round(gain,5)))
    for mode,rows in results.items():
        stable = len({row[:2] for row in rows})==1 and min(t[-1] for t in rows[:4])>0
        boundary = any(abs(t[3])>=3 for t in rows)
        print(seed,'shared/profile',mode,'stable',stable,'boundary',boundary,rows,flush=True)


if __name__=='__main__':
    for case in CASES:
        run(*case)
