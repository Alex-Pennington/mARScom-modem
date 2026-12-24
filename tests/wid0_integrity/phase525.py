# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the frozen consensus with alternative fold origins.
Cache only local matched products. Do not tune widths after this test."""
import numpy as np
from rank525 import interval_stats,widths,validate,matrix,read,root


def sweep(z,words):
    energy,cross=interval_stats(z,words)
    n=len(z.y[1])
    def part(values,a,b):
        return values[:,min(b,n)]-values[:,max(a,0)]
    def window(i,j):
        lo,hi=i*64-z.start,j*64-z.start
        def train(values):
            left=part(values,lo-128,lo-z.guard) if i else 0
            right=part(values,hi+z.guard,hi+128) if j<40 else 0
            return left+right
        gain=train(cross)/train(energy)
        out=np.zeros((len(words),2))
        for h in range(2):
            left=max(lo,h*1280-z.start)
            right=min(hi,(h+1)*1280-z.start)
            if right>left:
                out[:,h]=2*(gain.conj()*part(cross,left,right)).real-abs(gain)**2*part(energy,left,right)
        return out
    return np.stack([sum(window(max(0,j),min(40,j+w)) for j in range(-p,40,w))
                     for w in widths for p in range(w)])/np.vdot(z.y[1],z.y[1]).real


def check(z):
    words=np.unique(z.ranked[:,0].astype(np.int64))
    initial=np.flatnonzero(words==z.initial).item()
    stats=np.concatenate([sweep(z,words[i:i+128]) for i in range(0,len(words),128)],axis=1)
    by_width=np.split(stats,np.cumsum(widths)[:-1])
    qualified={}
    for width,folds in zip(widths,by_width):
        scores=folds.sum(2)
        winners=scores.argmax(1)
        for p,k in enumerate(winners):
            assert np.sum(scores[p]==scores[p,k])==1
            independent=1-validate(z,matrix(z,words[k]),1,width,p).sum()
            assert abs(scores[p,k]-independent)<1e-10
        k=winners[0]
        if k==initial or (folds[0,k]>folds[0,initial]).all():
            qualified[k]=qualified.get(k,0)+1
    choices=[k for k,n in qualified.items() if n>=2]
    if len(choices)!=1:
        print(z.seed,int(z.full[1]),'fallback',flush=True)
        return
    k=choices[0]
    print(z.seed,int(z.full[1]),'errors',(int(words[k])^z.truth).bit_count(),
          'winner counts by width',[(s.sum(2).argmax(1)==k).sum().item() for s in by_width],
          'both halves positive',int((stats[:,k]>stats[:,initial]).all(1).sum()),flush=True)


if __name__=='__main__':
    for p in sorted(root.glob('*.*.3')):
        check(read(*map(int,p.name.split('.')[:2])))
