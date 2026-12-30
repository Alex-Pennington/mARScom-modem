# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate label evidence from the effect of refitting the channel per word."""
from scales604gy import h,np,lists,ARMS,FRAMES,replay,distance,PANEL


def separate(t,r,gt,gr,used):
    """Per symbol: own-fit difference, two fixed fits, symmetric and residual."""
    def score(z,g):
        return (used*(2*(z*g.conj()).real-abs(g)**2)).sum(axis=1)
    tt,tr=score(t,gt),score(t,gr)
    rt,rr=score(r,gt),score(r,gr)
    fixed_t=tt-rt
    fixed_r=tr-rr
    sym=(used*((t-r)*(gt+gr).conj()).real).sum(axis=1)
    delta=(used*((t+r-gt-gr)*(gt-gr).conj()).real).sum(axis=1)
    np.testing.assert_allclose((fixed_t+fixed_r)/2,sym,atol=1e-9,rtol=0)
    np.testing.assert_allclose(tt-rr,sym+delta,atol=1e-9,rtol=0)
    return np.stack([tt-rr,fixed_t,fixed_r,sym,delta])


def components(target,word,z,used):
    lt,lr=h.labels(target),h.labels(word)
    same=lt==lr
    t,r=z[np.arange(40),:,lt],z[np.arange(40),:,lr]
    wt=h.weights()
    values=separate(t,r,wt@t,wt@r,used)
    np.testing.assert_array_equal(values[1:4,same],0)
    assert abs(values[0].sum()-(h.score(target,z,used)-h.score(word,z,used)).sum())<1e-8
    return values,same


def evaluate(seed,r,a):
    target,_,_,corr,used,raw=r
    arms=list(lists(a))
    pool=set().union(*arms)-{target}
    if not pool:
        print(seed,'no competitors')
        return
    common=set(arms[0])-{target}
    for frame,z in zip(FRAMES,[corr,raw]):
        data={w:components(target,w,z,used) for w in pool}
        margins={w:v.sum(axis=1) for w,(v,same) in data.items()}
        for name,c in zip(ARMS,arms):
            rows=np.stack([margins[w] for w in c if w!=target])
            print(seed,frame,name,len(rows),'nonwins',(rows[:,:4]<=1e-8).sum(axis=0).tolist(),
                  'ties',(abs(rows[:,:4])<=1e-8).sum(axis=0).tolist(),
                  'low',rows[:,:4].min(axis=0).round(4).tolist())
            common.intersection_update(w for w in c if w!=target and margins[w][3]<=1e-8)
        if seed==4801458:
            w,=[w for w in arms[0] if distance(target,w)==18 and arms[0][w]==9]
            values,same=data[w]
            assert arms[1][w]==9 and arms[2][w]==11
            print('18-bit',frame,'same labels',int(same.sum()),
                  'all',margins[w].round(6).tolist(),
                  'same',values[:,same].sum(axis=1).round(6).tolist())
    print('common nonwins',len(common),sorted(distance(target,w) for w in common))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    replay(evaluate)
