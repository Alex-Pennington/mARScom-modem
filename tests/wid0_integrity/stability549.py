# SPDX-License-Identifier: GPL-3.0-or-later
"""Check both split directions, all rivals, deletion and refit stability.
Keep the center nomination, original support, and all other eligibility
rules fixed. Use the receiver frequency and stationary complex model.
"""
from scipy.linalg import cho_solve_banded
from margin549 import (prepare, pairs, archive, replay, generate, sample, nominate,
                       np, encode, Metric, predict, models, reference, DRAWS,
                       TRIAL, FLIP, process_time)
from kernel547 import features, times, gram, design
from prune548 import fixtures
from null547 import refits


def cases():
    prepare()
    p = next(p for p in pairs() if p.seed==TRIAL)
    h = archive(p)
    _,_,sd,g,f,t = replay(p)
    for n,w in zip(DRAWS,generate(DRAWS)[1]):
        yield n,p,h,g[0]+sd*sample(w,f,t)
    for n,p,h,g,noise in fixtures(((5350501,5471002),(5411502,5472003))):
        yield n,p,h,noise if n==5472003 else g+noise


def gains(z,y,f,prior,side):
    # Refit each interval with a second omission. Accumulate normal
    # equations on contiguous runs, trimming both guards before whitening.
    hist,lam = prior
    base = hist.copy()
    base[:-1,:-1] += lam*np.eye(len(base)-1)
    t = times(z)
    m = np.arange(len(t))
    k = m+z.start
    seg = m//96%2
    use = (seg==side)&(m%96>=z.guard)&(m%96<96-z.guard)
    phi = features(t)
    a = np.column_stack([design(z.bank.mean(1).sum(0).T,t),y])
    pieces = {}
    for j in range(40):
        rows = np.flatnonzero(use&(k//64==j))
        if not len(rows):
            continue
        assert np.all(np.diff(rows)==1)
        parts = []
        for mask in range(4):
            left = 64*j+(z.guard if mask&2 else 0)
            right = 64*(j+1)-(z.guard if mask&1 else 0)
            selected = rows[(k[rows]>=left)&(k[rows]<right)]
            parts.append(gram(a[selected],f) if len(selected) else np.zeros_like(base))
        pieces[j] = np.array(parts)
    gain = np.zeros((41,len(y),2),complex)
    drop = np.arange(41)
    for j in np.unique(k[seg!=side]//64):
        normal = np.tile(base,(41,1,1))
        for i,options in pieces.items():
            if i==j:
                continue
            right = (i+1==j)|((drop==i+1)&(drop<40))
            left = (i-1==j)|(drop==i-1)
            trim = right.astype(int)+2*left
            keep = drop!=i
            normal[keep] += options[trim[keep]]
        coef = np.linalg.solve(normal[:,:-1,:-1],normal[:,:-1,-1:])
        rows = (k//64==j)&(seg!=side)
        gain[:,rows] = np.einsum('ti,dpi->dtp',phi[rows],coef.reshape(41,2,-1))
    np.testing.assert_allclose(gain[-1],predict(z,y,f,prior,side=side)[1],
                               rtol=1e-8,atol=1e-9)
    return gain


def response_bank(z,idx,whole=False):
    # Template at digit zero plus three differences per interval.
    frame = (z.start+idx)//64
    avg = z.bank.mean(1)
    a = (z.bank-avg[:,None]).transpose(0,1,3,2)[:,:,idx]
    if not whole:
        a *= (frame==np.arange(40)[:,None])[:,None,:,None]
    base = avg.sum(0).T[idx]+a[:,0].sum(0)
    return np.concatenate([base[None],(a[:,1:]-a[:,:1]).reshape(120,len(idx),2)])


def coefficients(words):
    d = encode(words)
    return np.column_stack([np.ones(len(d)),(d[:,:,None]==np.arange(1,4)).reshape(len(d),120)])


def scores(metric,z,y,words,gain,whole=False):
    bank = response_bank(z,metric.idx,whole)
    matrix = coefficients(words)
    x = np.einsum('btp,tp->bt',bank,gain[metric.idx])
    x[0] -= y[metric.idx]
    weighted = cho_solve_banded((metric.ch,True),x.T)
    energy = (x.conj()@weighted).real
    return -((matrix@energy)*matrix).sum(1)


def removals(metric,z,y,fit,words,whole=False):
    # Pairwise residuals. Removing scored rows requires a new precision
    # on the retained set. Apply the Schur complement in the precision.
    idx = metric.idx
    bank = models(z,words)[int(whole)][:,idx]
    r = np.einsum('wtp,dtp->dwt',bank,fit[:,idx])-y[idx]
    x = r.reshape(-1,len(idx))
    v = cho_solve_banded((metric.ch,True),x.T).T.reshape(r.shape)
    val = (r.conj()*v).real.sum(2)
    original = val[-1,1]-val[-1,0]
    gaps = np.empty((40,2))
    for j in range(40):
        select = np.flatnonzero(metric.group==j)
        both = np.array([40,j])
        costs = val[both].copy()
        if len(select):
            rhs = np.zeros((len(idx),len(select)))
            rhs[select,np.arange(len(select))] = 1
            p = cho_solve_banded((metric.ch,True),rhs)[select]
            u = v[both][:,:,select].reshape(4,-1)
            adjust = np.linalg.solve(p,u.T).T
            costs -= (u.conj()*adjust).real.sum(1).reshape(2,2)
        gaps[j] = costs[:,1]-costs[:,0]
    return original,gaps


def test(n,p,h,grid):
    bank,_,f,rot,prior = h
    pick,words,_,pools = nominate(p,h,grid)
    support = [any(pick in pool for pool in pools[k::2]) for k in (0,1)]
    ix = np.flatnonzero(words==pick).item()
    probe = [pick,pick^(1<<FLIP)]
    print(n,'pool',len(words),'support',support,'rival listed',probe[1] in words,flush=True)
    for (z,_,_),j in zip(bank,(1,0,2)):
        y = grid[j]*rot
        q,adv = refits(z,y,f,prior)
        d = encode(words)
        gap = q[:,np.arange(40),d].sum(2)
        full = gap[:,ix]-np.delete(gap,ix,axis=1).max(1)
        print(j,'full refit min and common advantage',np.round([full.min(),adv.min()],3))
        for side in (0,1):
            m = Metric(z,side,f,rot)
            g = gains(z,y,f,prior,side)
            ranks = []
            for whole in (False,True):
                v = scores(m,z,y,words,g[-1],whole)
                ranks.append(1+int((v>v[ix]+1e-7).sum()))
                if not whole and probe[1] in words:
                    check = v[ix]-v[words==probe[1]].item()
            nominal,omit = removals(m,z,y,g,probe)
            if probe[1] in words:
                np.testing.assert_allclose(nominal,check,atol=1e-7)
            print(j,side,'ranks',ranks,'pair',round(nominal,3),'failures',
                  (omit<=1e-7).sum(0).tolist(),'minima',omit.min(0).round(3).tolist(),
                  'worst',omit.argmin(0).tolist(),flush=True)
    if n!=5472003:
        print('nomination errors',(pick^reference(p.seed,p.block)).bit_count())


if __name__=='__main__':
    for case in cases():
        start = process_time()
        test(*case)
        print('CPU',round(process_time()-start,3),flush=True)
