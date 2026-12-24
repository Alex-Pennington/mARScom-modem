# SPDX-License-Identifier: GPL-3.0-or-later
"""Delete each 64-sample contribution from both fitting and evaluation.
Fixed lists, fixed lock, center grid. This is NOT a resampled front end.
"""
from copy import copy
from lock538 import generate, correlate, recover, sample
from shadow540 import OUT as shadow, grid, S, json, root
from redraw540 import OUT as redraw
from control540 import OUT as control, Path, np, reference
from consensus540 import receiver, losses
from phase537 import shifted
from refit536 import digits
from audit525 import matrix

# Two fragile unanimous errors, lowest-margin correct B3 in each set,
# one strong preserved control, one further exact B3.
CASES = [(5370503,4,5402004,redraw,False),(5370503,4,5405003,control/'1',True),
         (S,3,5401004,redraw,False),(S,3,5404001,control/'0',False),
         (5370503,3,5403001,redraw,False),(S,3,5401003,redraw,False)]


def reconstruct(s,i,seed,noise):
    z,base,band,d,f = receiver(s,i)
    folder = shadow if s==S else Path('noise537')
    clean,obs = [grid(s,i,folder,'part'+str(j)).y[1] for j in range(2)]
    np.testing.assert_allclose(clean+obs,z.y[1],atol=1e-12,rtol=0)
    original = json.loads((root/str(s)/'receiver').read_text())[2]
    _,(u,v) = generate([original,seed])
    a = np.zeros(len(obs)*2-1)
    a[::2] = abs(obs)**2-np.mean(abs(obs)**2)
    pos,freq = recover(u,obs,correlate(abs(u)**2,a,mode='valid').argmax())
    assert abs(f-freq)<1e-8
    k = pos+2*np.arange(len(obs))
    unit = sample(u,f,k)
    scale = np.vdot(unit,obs).real/np.vdot(unit,unit).real
    np.testing.assert_allclose(obs,scale*unit,rtol=0,atol=1e-8)
    m = copy(z)
    m.y = z.y.copy()
    m.y[1] = scale*sample(v,f,k)+(0 if noise else clean)
    return m,shifted(m,band,f,d,0)


def delete(z,words,radius,original):
    y = z.y[1]
    n = len(y)
    left = 64*np.arange(40)-z.start
    right = left+64
    weight = 1000/np.vdot(y,y).real
    result = np.empty_like(original)
    # All ordered pairs (omitted observation interval, scored interval)
    # that overlap in the original training mask.
    a = np.stack([left-radius*64,right+z.guard],axis=1)
    b = np.stack([left-z.guard,right+radius*64],axis=1)
    low = np.maximum(a[None,:,:],left[:,None,None])
    high = np.maximum(low,np.minimum(b[None,:,:],right[:,None,None]))
    j,t = np.where((high>low).any(2))
    encoded = digits((words[:,None]>>np.arange(40))&1)
    for start in range(0,len(words),32):
        group = encoded[start:start+32]
        x = np.zeros((len(group),2,n),complex)
        for k,row in enumerate(z.bank):
            active = np.flatnonzero(row.any((0,1)))
            sl = slice(active[0],active[-1]+1)
            x[:,:,sl] += row[group[:,k],:,sl]
        X = x.transpose(0,2,1)
        Y = np.concatenate((X,np.broadcast_to(y,(len(group),n))[:,:,None]),axis=2)
        pref = np.zeros((len(group),n+1,2,3),complex)
        np.cumsum(X.conj()[:,:,:,None]*Y[:,:,None,:],axis=1,out=pref[:,1:])
        def span(l,r):
            return pref[:,np.clip(r,0,n)]-pref[:,np.clip(l,0,n)]
        train = span(a,b).sum(2)
        sub = train[:,t]-span(low[j,t],high[j,t]).sum(2)
        hold = span(left,right)[:,t]
        energy = np.add.reduceat(abs(y)**2,np.maximum(0,left))
        g = np.linalg.solve(sub[:,:,:,:2],sub[:,:,:,2:])
        fit = (g.conj()*(hold[:,:,:,:2]@g-2*hold[:,:,:,2:])).sum((2,3)).real
        q = original[start:start+len(group)]
        new = q.sum(1,keepdims=True)-q
        change = (fit+energy[t])*weight-q[:,t]
        for h in range(40):
            new[:,h] += change[:,j==h].sum(1)
        result[start:start+len(group)] = new
    return result


def direct(z,w,r,h):
    x = matrix(z,w)
    y = z.y[1]
    k = np.arange(len(y))+z.start
    keep = (k//64!=h)
    total = 0.
    for t in range(40):
        if t==h:
            continue
        a,b = 64*t,64*t+64
        train = keep&((k<a-z.guard)|(k>=b+z.guard))&(k>=a-r*64)&(k<b+r*64)
        g,_,rank,_ = np.linalg.lstsq(x[train],y[train],rcond=None)
        assert rank==2
        mask = k//64==t
        total += np.sum(abs(y[mask]-x[mask]@g)**2)
    return total*1000/np.vdot(y,y).real


def test(s,i,seed,folder,noise):
    models = reconstruct(s,i,seed,noise)
    with np.load(folder/f'{s}_{i}_{seed}.npz') as data:
        words,loss = data['words'],data['loss']
    leaders = loss.sum(2).argmin(1)
    assert len(set(leaders))==1
    best = leaders[0]
    gaps = []
    for m,z in enumerate(models):
        for l,r in enumerate((3,5)):
            v = loss[2*m+l]
            np.testing.assert_allclose(v,losses(z,words,r),atol=1e-7,rtol=0)
            revised = delete(z,words,r,v)
            delta = revised-revised[best]
            delta[best] = np.inf
            rival,h = np.unravel_index(delta.argmin(),delta.shape)
            for k in (best,rival):
                np.testing.assert_allclose(direct(z,words[k],r,h),revised[k,h],atol=1e-7,rtol=0)
            gaps.append(delta.min(0))
    gaps = np.array(gaps)
    print(seed,'errors',None if noise else int(words[best]^reference(s,i)).bit_count(),
          'min leads',np.round(gaps.min(1),4),'veto intervals',np.where(gaps.min(0)<=1e-7)[0],flush=True)


if __name__=='__main__':
    for case in CASES:
        test(*case)
