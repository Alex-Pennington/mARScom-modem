# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the previous agreed word predict residual frequency at a stop?
Score the stored target as a diagnostic. No pending word is released.
Compare zero correction with a single preceding-word profile at its own timing.
"""
from acquisition544 import Path, patch, passes, reference, np, json
import passband533
from transfer536 import grid, matrix, times
from delay535 import estimate, BANDS
from rotation542 import profile
from freeze543 import copy, shifted, proposals
from nested544 import select


def audit(s,i,noise):
    folder = Path('acquisition544')/str(noise)
    with patch.object(passband533,'ROOT',folder):
        r = passband533.read(s)
    fits = estimate(r)
    b,integer,d,_,_ = fits[-1]
    band = BANDS[b]
    z = grid(s,i,folder,'stock')
    prev = grid(s,i-1,folder,'stock')
    agreed = passes(s,i-1,folder,'stock')
    native = passes(s,i,folder,'stock')
    print(s,noise,'delay',z.lag,'folds',[(u,v,w,round(x,3)) for u,v,w,x,_ in fits],flush=True)
    if not z.lag or len(set(agreed))!=1 or band!=(450,2550):
        print('unavailable')
        return
    neighbor = shifted(prev,band,r.frequency,d,0)
    hz,_,_ = profile(matrix(neighbor,agreed[0]),prev.y[1],times(prev),2,np.arange(-24,25)/8)
    print('previous Hz',hz)
    models = [shifted(z,band,r.frequency,d,k-1) for k in range(3)]
    for delta in dict.fromkeys([0.,hz]):
        if abs(delta)>=3:
            print('frequency boundary')
            continue
        rot = np.exp(-2j*np.pi*delta*times(z)*1280/4800)
        pools = proposals(z,models,rot,z.y,True)
        words = np.unique(np.concatenate(pools+[np.array(native)]))
        m = copy(models[1])
        m.y = z.y*rot
        pick,stage = select(m,pools,words,r.frequency+delta)
        truth = reference(s,i)
        print(delta,len(words),'coverage',[int(truth in p) for p in pools],
              stage,None if pick is None else int(pick^truth).bit_count(),flush=True)


if __name__=='__main__':
    for s,i,noise in [(5420505,1,5441002),(5420502,5,5441006)]:
        audit(s,i,noise)
