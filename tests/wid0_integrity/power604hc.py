# SPDX-License-Identifier: GPL-3.0-or-later
"""One symmetric frequency score for all WID 0 word lists and views."""
from blend604ha import bound,ARMS,lists,replay,np,h,PANEL,distance

BINS=np.minimum(np.arange(40),40-np.arange(40))
MULT=np.bincount(BINS)
WEIGHTS={'DC':np.eye(21)[0],'low':np.r_[1.,2.,np.zeros(19)]/3,'mean':MULT/40}


def frozen():
    p=np.zeros(21)
    p[[0,1,2,5,10,11,12,13,14,16,17,18]]=[
        .0614534213,.1270591919,.0667965945,.3353030106,.0334403795,.0533649960,
        .0536785051,.0127800826,.0139089192,.0372303773,.0593761807,.1456083413]
    return p/p.sum()


def samples(word,z,used):
    return z[np.arange(40),:,h.labels(word)]*used


def spectrum(x):
    # Keep the two signs equally weighted. Return mean power per bin.
    power=(abs(np.fft.fft(x,axis=0,norm='ortho'))**2).sum(axis=1)
    result=np.bincount(BINS,weights=power)/MULT
    np.testing.assert_allclose(result@MULT,(abs(x)**2).sum(),rtol=1e-12,atol=1e-8)
    return result


def compare(target,c,z,used):
    x=samples(target,z,used)
    ref=spectrum(x)
    return {word:ref-spectrum(samples(word,z,used)) for word in sorted(c) if word!=target}


def collect(seed,r,a):
    t,_,_,corr,used,raw=r
    arms=list(lists(a))
    assert all(t in arm for arm in arms)
    pool=set().union(*arms)
    if len(pool)==1:
        print(seed,'sole correct')
        return {}
    result={}
    for view,z in enumerate((corr,raw)):
        delta=compare(t,pool,z,used)
        for name,c in zip(ARMS,arms):
            rows=np.stack([delta[w] for w in c if w!=t])
            print(seed,view,name,'rivals',len(rows),'nonwins',
                  [int((rows@p<=1e-8).sum()) for p in WEIGHTS.values()])
        for w,v in delta.items():
            result[seed,view,w]=(distance(t,w),v)
    return result


def summary(data):
    labels=sorted(data)
    m=np.stack([data[k][1] for k in labels])
    for name,p in WEIGHTS.items():
        vals=m@p
        print(name,'nonwins',int((vals<=1e-8).sum()),'min',float(vals.min()))
    w,v,lo,hi=bound(m)
    print('rows',len(m),'bounds',lo,hi)
    print('bin weights',[(i,round(float(x),10)) for i,x in enumerate(w) if x>1e-9])
    print('active competitors',[(s,k,data[s,k,z][0],round(float(x),7))
                                for (s,k,z),x in zip(labels,v) if x>1e-9])
    for s in sorted({k[0] for k in labels}):
        for j in (0,1):
            where=np.array([k[:2]==(s,j) for k in labels])
            b=m[where]
            print(s,j,'distinct',len(b),'fixed nonwins',int((b@w<=1e-8).sum()),
                  'minimum',float((b@w).min()),'best separate',bound(b)[2])
    assert (m@frozen()).min()>lo-1e-5
    return w


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    data={}
    replay(lambda s,r,a:data.update(collect(s,r,a)))
    summary(data)
