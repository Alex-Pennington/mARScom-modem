# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the 5411503 B5 misses require a better list or better evidence?
Attach truth only after generating candidates. Exact-waveform oracle.
"""
from digit547 import (prepare, pairs, archive, replay, generate, sample, predict,
                      reference, baseline, closed, objectives, np, digits)
from projection547 import bank, rank_word, whitening, bits, margins, winner


def run():
    prepare()
    p = next(p for p in pairs() if p.seed==5411503)
    assert p.block == 5
    hist = archive(p)
    models,_,freq,rot,prior = hist
    z = models[0][0]
    _,_,sd,g,f,t = replay(p)
    truth = reference(p.seed,p.block)
    _,delta,_,base,_,_ = bank(p.seed,p.block,truth,p.before,t[1,0],f,len(rot))
    np.testing.assert_allclose(base,g[0,1],rtol=0,atol=1e-8)
    change = delta.reshape(40,4,-1)*rot
    mean = change.mean(1)
    centered = change-mean[:,None]
    for seed,wave in zip([5471005,5471006],generate([5471005,5471006])[1]):
        noise = sd*10**.1*sample(wave,f,t)
        grid = g[0]+noise
        old = baseline(p,hist,grid)
        q = [predict(m,grid[j]*rot,freq,prior)[0] for j,(m,_,_) in zip((1,0,2),models)]
        pool = np.unique(np.concatenate(old+[closed(v)[0] for v in q]))
        assert truth not in pool
        labels = digits((np.r_[pool,truth][:,None]>>np.arange(40))&1)
        residual = noise[1]*rot-mean.sum(0)
        exact = np.empty((40,4))
        for j in range(40):
            idx = np.flatnonzero((z.start+np.arange(len(rot)))//64 == j)
            error = residual[idx]-centered[j][:,idx]
            exact[j] = -(abs(whitening(len(idx),freq,.001) @ error.T)**2).sum(0)
        for name,row in [('receiver',q[0]),('oracle',exact)]:
            totals = np.array(objectives(row,labels)).sum(2)
            gap = totals[:,-1]-totals[:,:-1].max(1)
            print(seed,name,'rank',rank_word(row,truth),'leader errors',
                  (winner(row)[0]^truth).bit_count(),'score deletion wins',
                  int((margins(row,bits(truth))[:40]>1e-8).sum()),
                  'lead over existing reduced/main/joint',gap.round(4),flush=True)


if __name__=='__main__':
    run()
