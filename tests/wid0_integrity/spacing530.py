# SPDX-License-Identifier: GPL-3.0-or-later
"""Select delay and common timing on training chips for each held-out quarter."""
from gate530 import fit524, root, np, patch
from close524 import heldout


def compare(seed):
    with patch.object(fit524,'root',root/str(seed)):
        d,_,chips,y = fit524.read(seed)
    k,single,local = fit524.basis(chips,d)
    v = y[:,k]
    base = heldout(v,single)[:,1]
    short = {}
    for center in (-7,-5,5,7):
        for lag,model in zip(center+fit524.offset,fit524.basis(chips,center)[2]):
            if abs(lag)<8:
                short[lag]=model
    assert len(short)==32
    for label,lags,models in [('native',d+fit524.offset,local),
                              ('close',np.array(list(short)),np.stack(list(short.values())))]:
        rows = heldout(v,models)
        spacing = lags[rows[:,0].astype(int)]
        gains = (base-rows[:,1])/(abs(v)**2).sum()
        print(seed,d,label,spacing,np.round(1000*gains,3),flush=True)


if __name__=='__main__':
    for seed in [4710365,4701030,5270602,4700985,5291602,5291603,5290102,4806902]:
        compare(seed)
