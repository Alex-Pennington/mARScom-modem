# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare phase increments at a fixed offset across 1..8 symbol intervals."""
from within604hk import replay,PRIOR,h,np,bound,EPS,distance


def frozen():
    return np.array([0.,.23775756447553964,.1855305874702507,.27798144489776705,
                     0.,.2535975426350626,.04513286052137999,0.])


def products(x,used):
    if x.shape!=used.shape or x.ndim!=2 or len(x)<=8 or not np.isin(used,[0,1]).all():
        raise ValueError('need one binary mask per correlation')
    mask=used.astype(bool)
    if not np.isfinite(x[mask]).all() or (abs(x[mask])==0).any():
        raise ValueError('no phase for a zero or nonfinite active correlation')
    unit=np.zeros_like(x,dtype=complex)
    unit[mask]=x[mask]/abs(x[mask])
    pairs=[]
    for lag in range(1,9):
        same=mask[lag:]&mask[:-lag]
        if not same.any():
            raise ValueError('empty lag')
        pairs.append((unit[lag:]*unit[:-lag].conj())[same].mean())
    return np.array(pairs)


def features(w,z,used):
    x=z[np.arange(40),:,h.labels(w)]
    increments=products(x,used)
    return np.r_[h.score(w,z,used).sum(),increments.real.mean(),abs(increments).mean(),
                 abs(increments)]


def frame(t,words,z,used):
    ref=features(t,z,used)
    return np.stack([ref-features(w,z,used) for w in words])


def collect(seed,r):
    if seed not in PRIOR:
        return []
    t,opts,c,corr,used,raw=r
    assert t in c and len(c)>1
    first={}
    for i,(_,a,b) in enumerate(opts):
        if a==b:
            first.setdefault(a,i)
    assert first.keys()==c.keys()
    words=sorted(set(c)-{t},key=first.get)
    result=[]
    for name,z in [('native',corr),('flat',raw)]:
        M=frame(t,words,z,used)
        np.testing.assert_allclose(M[:,2],M[:,3:].mean(axis=1),atol=1e-14,rtol=0)
        idx=M[:,:3].argmin(axis=0)
        print(seed,name,len(words),'losses',(M[:,:3]<-EPS).sum(axis=0).tolist(),
              'ties',(abs(M[:,:3])<=EPS).sum(axis=0).tolist(),
              'minimum',M[:,:3].min(axis=0).round(7).tolist(),
              'strongest rival first indices',[first[words[j]] for j in idx])
        for w,row in zip(words,M):
            result.append(((seed,name,first[w],distance(t,w),c[w]),row))
    return result


def analyze(rows):
    ids,matrix=zip(*rows)
    M=np.stack(matrix)
    assert M.shape==(334,11)
    w,v,lo,hi=bound(M[:,3:])
    assert abs(lo-.0053251506889522)<1e-8
    assert abs((M[:,3:]@frozen()).min()-lo)<1e-8
    np.testing.assert_array_equal((M[:,:3]<-EPS).sum(axis=0),[2,10,9])
    assert not (abs(M[:,:3])<=EPS).any()
    print('losses per column',(M < -EPS).sum(axis=0).tolist(),
          'bounds',lo,hi,'weights',w.tolist())
    for i in np.where(v>1e-9)[0]:
        print('limiting row',ids[i],float(v[i]),M[i,3:].round(6).tolist())
    return w,lo,hi


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    rows=[]
    replay(lambda seed,r:rows.extend(collect(seed,r)))
    analyze(rows)
