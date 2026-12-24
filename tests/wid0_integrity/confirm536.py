# SPDX-License-Identifier: GPL-3.0-or-later
"""Confirm an existing refinement using gain estimates shared by all words.
Only the gain fit excludes the scored samples. Projection still sees the block.
"""
from time import process_time
from hashlib import sha256
from mix535 import probe, outcome
from transfer536 import (ROOT, np, json, entry, EPS, block, grid, union, translate,
                         times, estimate_gains, fixed, context)


def held(z,width):
    # Hold out consecutive Walsh intervals plus the native guard on each side.
    sample = z.start+np.arange(z.y.shape[1])
    common = z.bank.mean(axis=1).sum(axis=0).T
    t = times(z)
    gains = np.empty((2,3,len(t)),complex)
    count = np.zeros(len(t),int)
    for i in range(0,40,width):
        lo,hi = i*64,min(i+width,40)*64
        use = (sample<lo-z.guard)|(sample>=hi+z.guard)
        test = (sample>=lo)&(sample<hi)
        gains[:,:,test] = estimate_gains(common[use],z.y[:,use],t[use],t[test],2)
        count[test] += 1
    assert (count==1).all() and np.isfinite(gains).all()
    return gains


def verify(seed,i,base,z,r,band,pair,ds):
    words = union(z,base,band,r.frequency,pair)
    selected = words==base[1]
    assert selected.sum()==1
    ok = True
    for d in ds:
        m = translate(z,band,r.frequency,d)
        for width in (1,4):
            v = fixed(m,words,held(m,width))
            target = v[selected][0]
            gap = target-v[~selected].max(0)
            ok &= bool(min(gap)>EPS and min(target)>0)
            print(seed,i,len(words),d,width,'refined margin',np.round(1000*gap,3),
                  'ranks',1+(v>target+EPS).sum(0),flush=True)
    return ok


def decide(seed,stock):
    i = stock[4]
    if not stock[2] and (ROOT/str(seed)/f'stock.{i}').exists():
        if not block(seed,i)[0][1]:
            return stock,'no lag'
    spec = entry(seed,stock)
    if isinstance(spec,str):
        return stock,spec
    r,band,pair,ds = spec
    base = block(seed,i)[1]
    if not verify(seed,i,base,grid(seed,i,ROOT,'stock'),r,band,pair,ds):
        return stock,'rank'
    out,why = probe(seed,stock,{i:base[1]})
    return (out if why=='clean' else stock),why


def trial(seed):
    p = ROOT/str(seed)
    t,_,_,digest,[stock] = json.loads((p/'receiver').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest==(p/'ready').read_text()
    start = process_time()
    out,why = decide(seed,stock)
    elapsed = process_time()-start
    ref = (p/'reference').read_text()
    labels = [outcome(x,ref,t[8])[0] for x in (stock,out)]
    print(seed,why,*labels,out[3],round(elapsed,3),flush=True)
    return labels


if __name__=='__main__':
    for s in (5350503,5302203,5300401,5310204,5320602,5350501,5351501):
        trial(s)
    # Diagnostic only. Never bypass the first stop in the decision above.
    r,band,pair,ds,base,_,z,_ = context(5350502,5)
    assert not verify(5350502,5,base,z,r,band,pair,ds)
