# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed truth/rival pair only. Does shortening or extending the linear
gain model stabilize all leave-one-out predictions at every observed lag?
Do not use labels to prune the proposal union or change any gate.
"""
from order544 import intervals
from nested544 import weights
from delay545 import freeze, np, CASES, reference
from rival545 import common, design


def pair_scores(m,pair,f,degree):
    gram, = intervals(m,np.array(pair),f,.001,True)
    idx = [*range(degree+1),*range(3,4+degree),6]
    g = gram[1][...,idx,:][...,idx]
    n = len(idx)
    train = (weights()@g.reshape(3,160,-1).transpose(1,0,2).reshape(160,-1))
    train = train.reshape(40,40,3,n,n).transpose(2,0,1,3,4)
    gain = np.linalg.solve(train[...,:-1,:-1],train[...,:-1,-1:])
    shared = np.broadcast_to(gain[-1:],gain[:2].shape)
    test = g[:2,:,0,None]
    scale = 1000/test[0,...,-1,-1].real.sum()
    out = []
    for model in (shared,gain[:2],(shared+gain[:2])/2):
        q = np.concatenate((model,-np.ones_like(model[...,:1,:])),axis=-2)
        loss = (q.conj()*(test@q)).sum((-2,-1)).real
        gap = (loss[1]-loss[0])*scale
        v = gap.diagonal()
        out.append(np.r_[v.sum(),v.sum()-v,gap.sum(0)-v])
    return np.stack(out)


def run():
    pair = None
    for s,i,seed in (CASES[0],CASES[2]):
        models,_,words,f,d = freeze(s,i,seed)
        if pair is None:
            l = common(models[d],f,design(words),10).sum(0).argmin()
            pair = [reference(s,i),int(words[l])]
            assert int(pair[0]^pair[1]).bit_count()==22
        for degree in (0,1,2):
            v = np.stack([pair_scores(m,pair,f,degree) for m in models.values()])
            assert np.isfinite(v).all()
            full = v[:,:,41:]
            at = v[list(models).index(d)]
            if seed==5441006 and degree==1:
                np.testing.assert_allclose(at[0,[0,11,51]],[4.05709,1.02024,-2.85401],atol=.00001,rtol=0)
            print(seed,degree,'worst nominal/drop/refit by model',np.round(
                np.stack([v[:,:,0].min(0),v[:,:,1:41].min((0,2)),full.min((0,2))]),5),
                  'all-delay fit omit 10',np.round(at[:,51],5),
                  'reversals by model',np.sum(full<0,axis=(0,2)),flush=True)
            print('refit failure intervals',np.flatnonzero(full.min((0,1))<=0))


if __name__=='__main__':
    run()
