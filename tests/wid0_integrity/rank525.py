# SPDX-License-Identifier: GPL-3.0-or-later
"""Held-out single-path scores over the received union. No labels in selection."""
import sys
import numpy as np
from audit525 import read,validate,matrix,focus,root,digits

widths=(1,2,4,10)


def interval_stats(z,words):
    # Cumulative template energy and complex matched filter at every sample.
    y=z.y[1]
    encoded=digits((words[:,None]>>np.arange(40))&1)
    x=np.zeros((len(words),len(y)+1),complex)
    for j in range(40):
        bank=z.bank[j,:,0]
        active=np.flatnonzero((bank!=0).any(0))
        lo,hi=active[0],active[-1]+1
        x[:,lo+1:hi+1]+=bank[encoded[:,j],lo:hi]
    energy=np.cumsum(abs(x)**2,axis=1)
    x[:,1:]=x[:,1:].conj()*y
    return energy,np.cumsum(x,axis=1)


def evaluate(z,words,spans=widths):
    n=z.y.shape[1]
    power,rhs=interval_stats(z,words)
    def section(values,a,b):
        return values[:,min(n,b)]-values[:,max(0,a)]
    results=[]
    for width in spans:
        gains=[]
        for j in range(0,40,width):
            lo=j*64-z.start
            hi=lo+width*64
            def train(values):
                before=section(values,lo-128,lo-z.guard) if lo>0 else 0
                after=section(values,hi+z.guard,hi+128) if hi+z.guard<n else 0
                return before+after
            norm=train(power)
            assert np.all(norm>0)
            g=train(rhs)/norm
            saved=2*(g.conj()*section(rhs,lo,hi)).real-abs(g)**2*section(power,lo,hi)
            gains.append(saved)
        results.append(np.stack(gains,axis=1))
    return [x/np.vdot(z.y[1],z.y[1]).real for x in results]


def scores(z,spans=widths):
    words=np.unique(z.ranked[:,0].astype(np.int64))
    chunks=[evaluate(z,words[j:j+128],spans) for j in range(0,len(words),128)]
    return words,[np.vstack(parts) for parts in zip(*chunks)]


def inspect(z):
    words,rows=scores(z)
    truth=np.flatnonzero(words==z.truth)
    print(z.seed,'block',int(z.full[1]),'size',len(words),'refined / stock / expanded errors',
          [(x^z.truth).bit_count() for x in (z.initial,z.stock,z.union)])
    for width,parts in zip(widths,rows):
        s=parts.sum(1)
        top=s.argmax()
        rival=int(words[top])
        orig=np.flatnonzero(words==z.initial).item()
        for i in {top,orig}:
            x=matrix(z,words[i])
            np.testing.assert_allclose(s[i],1-validate(z,x,1,width).sum(),rtol=0,atol=1e-11)
        print(width,'truth rank',1+int((s>s[truth.item()]).sum()) if len(truth) else None,
              'errors',(rival^z.truth).bit_count(),'advantage',round(s[top]-s[orig],6),
              'per half',np.round((parts[top]-parts[orig]).reshape(2,-1).sum(1),6).tolist(),
              'winner over runner-up',round(s[top]-np.partition(s,-2)[-2],6),flush=True)


if __name__=='__main__':
    for seed in list(map(int,sys.argv[1:])) or focus:
        for path in sorted(root.glob(f'{seed}.*.3')):
            inspect(read(seed,int(path.name.split('.')[1])))
