# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate the linear and quadratic effects of the realized noise.
Only the paired, frozen lists have a meaningful clean counterfactual."""
import numpy as np
from fold522 import scores, cache
from localize522 import families


def analyze(name,timing):
    with np.load(cache/f'{name}-{timing}.npz') as z:
        G,B,p,q = (z[k] for k in ('G','B','penalty','power'))
        j = int(z['truth'])
    for origin in (0,5):
        # C + a*(N-C), for a in {1,0,-1}; train and test can differ.
        channels = np.concatenate([B,2*B[:,:,:,1:]-B[:,:,:,0:1]],axis=3)
        rows = scores(G,channels,p,q,origin).reshape(len(G),40,3,3)
        clean = rows[:,:,1,1]
        train = (rows[:,:,0,1]-rows[:,:,2,1])/2
        test = rows[:,:,1,0]-clean
        squared = (rows[:,:,0,1]+rows[:,:,2,1])/2-clean
        interaction = rows[:,:,0,0]-rows[:,:,0,1]-test
        parts = np.stack([clean,train,test,squared,interaction],axis=2)
        for a,x in enumerate((1,0,-1)):
            for b,y in enumerate((1,0,-1)):
                np.testing.assert_allclose(parts@[1,x,y,x*x,x*y],rows[:,:,a,b],
                                           rtol=0,atol=1e-12)
        # Independently confirm the combined quadratic effect by fitting
        # only the measured noise and predicting its held-out samples.
        noise = B[:,:,:,0:1]-B[:,:,:,1:2]
        quad = scores(G,noise,p,q,origin)[:,:,0]
        np.testing.assert_allclose(quad,squared+interaction,atol=1e-12,rtol=0)
        total = parts.sum(1)
        ranks = []
        for weights in ([1,1,1,1,1],[1,1,1,0,0],[1,1,0,1,1],
                        [1,0,1,1,1],[1,0,0,1,1],[1,-1,-1,1,1]):
            values = total@weights
            ranks.append(1+int((values>values[j]).sum()))
        win = total.sum(1).argmax()
        diff = parts[j]-parts[win]
        net = diff.sum(0)
        assert net.sum()<0
        k = diff[:,2].argmin()
        print(name,timing,origin,*ranks,'parts',*np.round(net*1e4,3),
              'worst',k,round(1e4*diff[k,2],3),flush=True)


if __name__=='__main__':
    for name in families:
        for timing in ('mid','prev'):
            analyze(name,timing)
