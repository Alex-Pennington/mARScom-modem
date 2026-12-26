# SPDX-License-Identifier: GPL-3.0-or-later
"""Test every closed rival after each single Walsh score deletion.
Freeze gain fits. No claim of withholding a sample from other fits.
"""
from stress546 import (models, pairs, scores, patch, np, bits, reference,
                       replay, prepare, generate, sample, paths)
from list514 import outputs


def margins(q,word):
    a,b,c,d = q.T
    ll = np.stack([np.maximum(a,b)-np.maximum(c,d),
                   np.maximum(a,c)-np.maximum(b,d)],axis=1)
    idx = np.arange(80)*11%80
    weights = ll.ravel()[idx].reshape(40,2,1)
    weights = weights*(np.arange(41)!=idx.reshape(40,2,1)//2)
    state = np.arange(64)
    pred = state//2
    reg = 2*pred+state%2
    one,two = outputs(np.stack([reg,reg+64]))
    # All other starting states can only close on a different word.
    # For the selected start, explicitly inject the first differing bit
    # from the equal prefix into the rival frontier at each step.
    start = int(word[-6:]@(1<<np.arange(5,-1,-1)))
    cur = start
    equal = np.zeros(41)
    rival = np.full((64,64,41),-np.inf)
    rival[state,state] = 0
    rival[start,start] = -np.inf
    for bit,(u,v) in zip(word,weights):
        m = (1-2*one[:,:,None])*u+(1-2*two[:,:,None])*v
        rival = np.maximum(rival[:,pred]+m[0],rival[:,pred+32]+m[1])
        dest = (2*cur+bit)%64
        other = dest^1
        rival[start,other] = np.maximum(rival[start,other],equal+m[cur//32,other])
        equal += m[cur//32,dest]
        cur = dest
    assert cur==start
    return equal-rival[state,state].max(0)


def validate():
    q = np.random.default_rng(5463000).normal(size=(40,4))
    words,_,v = paths(q,2)
    chosen = words[v.argmax()]
    gaps = margins(q,chosen)
    for j in range(41):
        trial = q.copy()
        if j<40:
            trial[j] = 0
        w,_,s = paths(trial,2)
        a,b,c,d = trial.T
        from list514 import digits
        u = digits(chosen[None])[0]
        val = ((1-2*(u//2))*(np.maximum(a,b)-np.maximum(c,d))+
               (1-2*(u%2))*(np.maximum(a,c)-np.maximum(b,d))).sum()
        np.testing.assert_allclose(gaps[j],val-s[(w!=chosen).any(1)].max(),atol=1e-9)
    assert (margins(np.zeros_like(q),chosen)==0).all()


def audit(p,bank,grid):
    results = []
    for j,(z,y,f) in zip([1,0,2],bank):
        x = grid[j]*(y/p.z.y[j])
        weighted = scores(p,z,x,f,None)
        with patch('bitrisk546.whitening',lambda n,*args:np.eye(n)):
            raw = scores(p,z,x,f,None)
        results.append((raw,weighted))
    for qs in zip(*results):
        picks = [w[s.argmax()] for w,_,s in (paths(q,1) for q in qs)]
        if not (np.array(picks)==picks[0]).all():
            yield None
            continue
        gaps = np.array([margins(q,picks[0]) for q in qs])
        assert gaps[:,40].min()>0
        yield picks[0],int((gaps[:,:40]<=1e-8).sum()),int(gaps[0,:40].argmin())


def run():
    validate()
    prepare()
    seeds = [4806902,5350501,5410501,5411503,5420505]
    for p in pairs():
        if not p.delivered:
            continue
        bank = list(models(p))
        _,_,sd,g,f,t = replay(p)
        first = 5462001+2*seeds.index(p.seed)
        for k,noise in enumerate(generate([first,first+1])[1]):
            null = sd*sample(noise,f,t)
            for label,grid in (('nominal',g[0]+null),('stress',g[0]+null*10**.1),('null',null)):
                row = []
                for result in audit(p,bank,grid):
                    if result is None:
                        row.append(None)
                        continue
                    w,count,idx = result
                    errors = None if label=='null' else int((w!=bits(reference(p.seed,p.block))).sum())
                    row.append((errors,count,idx))
                print(first+k,label,row,flush=True)


if __name__=='__main__':
    run()
