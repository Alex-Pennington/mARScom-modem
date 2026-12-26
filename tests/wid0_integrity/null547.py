# SPDX-License-Identifier: GPL-3.0-or-later
"""Does a nested refit expose the stable noise-only choice on 5472003?
Keep proposal union fixed. Compare actual support and zero-signal prediction.
The noisy target replaces a word after a real synthetic prefix.
"""
from controls547 import (SimpleNamespace, prepare, archive, replay, generate,
                         sample, stock, root, passes)
from kernel547 import np, gram, design, times, features, white, predict
from digit547 import closed, digits, baseline


def refits(z, y, freq, prior):
    # Index 40 means omit only the scored interval. Other columns exclude
    # one more interval and both guards from every gain estimate.
    history, penalty = prior
    t = times(z)
    k = z.start+np.arange(len(t))
    avg = z.bank.mean(1)
    common = avg.sum(0).T
    a = np.column_stack([design(common,t),y])
    phi = features(t)
    train = history.copy()
    train[:-1,:-1] += np.eye(len(train)-1)*penalty
    blocks = [np.flatnonzero(k//64==j) for j in range(40)]
    parts = []
    for j,idx in enumerate(blocks):
        masks = [idx,idx[k[idx] < 64*(j+1)-z.guard],idx[k[idx]>=64*j+z.guard],
                 idx[(k[idx] < 64*(j+1)-z.guard)&(k[idx]>=64*j+z.guard)]]
        parts.append([gram(a[mask],freq) if len(mask) else np.zeros_like(train)
                      for mask in masks])
    value = np.zeros((41,40,4))
    advantage = np.zeros((41,40))
    for j,idx in enumerate(blocks):
        normal = np.tile(train,(41,1,1))
        drop = np.arange(41)
        for h,choices in enumerate(parts):
            if j == h:
                continue
            trim = ((j==h+1)|((drop==h+1)&(drop<40))).astype(int)
            trim += 2*((j==h-1)|(drop==h-1))
            normal[drop!=h] += np.array(choices)[trim[drop!=h]]
        coef = np.linalg.solve(normal[:,:-1,:-1],normal[:,:-1,-1:])
        g = np.einsum('ti,dpi->dtp',phi[idx],coef.reshape(41,2,-1))
        bank = (z.bank[j]-avg[j])[:,:,idx].transpose(0,2,1)
        mu = (common[idx]*g).sum(2)
        err = y[idx]-mu
        e = err[:,None,:]-np.einsum('itp,dtp->dit',bank,g)
        w = white(len(idx),freq)
        value[:,j] = -(abs(e @ w.T)**2).sum(2)
        advantage[:,j] = np.linalg.norm(w@y[idx])**2-(abs(err@w.T)**2).sum(1)
        value[j,j] = 0
        advantage[j,j] = 0
    return value,advantage.sum(1)


def audit(p,hist,grid,noise):
    bank,_,freq,rot,prior = hist
    existing = baseline(p,hist,grid)
    data = []
    for (z,_,_),j in zip(bank,(1,0,2)):
        y = grid[j]*rot
        q,_ = predict(z,y,freq,prior)
        full,adv = refits(z,y,freq,prior)
        np.testing.assert_allclose(q,full[40],atol=1e-7,rtol=1e-9)
        data.append((full,adv,closed(q)[0]))
    words = np.unique(np.concatenate(existing+[r[2] for r in data]))
    d = digits((words[:,None]>>np.arange(40))&1)
    totals = np.stack([v[:,np.arange(40),d].sum(2) for v,_,_ in data])
    k = totals[0,40].argmax()
    pick = int(words[k])
    diff = totals[:,:,k]-np.delete(totals,k,axis=2).max(2)
    adv = np.stack([r[1] for r in data])
    support = [any(pick in pool for pool in existing[j::2]) for j in (0,1)]
    print('count',len(words),'nominal gaps',diff[:,40].round(3),
          'refit reversals',(diff[:,:40]<=1e-7).sum(1),'support',support,
          'common vs zero min/max',np.round([adv.min(),adv.max()],3),flush=True)
    if not noise:
        from transfer546 import reference
        print('center errors',int(pick^reference(p.seed,p.block)).bit_count(),flush=True)


def run():
    prepare()
    seed = 5411502
    _,a,b = passes(seed,4,root,'stock')
    p = SimpleNamespace(seed=seed,block=4,z=stock.grid(seed,4,root,'stock'),before=a,after=b)
    hist = archive(p)
    _,_,sd,g,f,t = replay(p)
    for number,wave in zip([5472003,5473001,5473002],generate([5472003,5473001,5473002])[1]):
        noise = sd*10**.1*sample(wave,f,t)
        for null in (False,True):
            print(number,'null' if null else 'signal',flush=True)
            audit(p,hist,noise if null else g[0]+noise,null)


if __name__=='__main__':
    run()
