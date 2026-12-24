# SPDX-License-Identifier: GPL-3.0-or-later
"""Reconstruct both trellis lists and compare paired words with identical samples."""
from types import SimpleNamespace
import numpy as np
from capture525 import root,focus
from list514 import digits
from pairs521 import generated
from missing520 import count
from prune524 import trace
from cross524 import first
from lag523 import held


def read(seed,index=1):
    path=root/f'{seed}.{index}.3'
    raw=np.fromfile(path)
    base,spacing=[np.fromfile(path.with_suffix('.'+arm)) for arm in '02']
    np.testing.assert_array_equal(base,spacing)
    np.testing.assert_array_equal(base[:9],raw[:9])
    symbol,block,n,start,guard,step,inc,delay,initial,winner=map(int,raw[:10])
    assert block==index and inc==11 and step==96
    soft=np.empty((2,80))
    soft[:,np.arange(80)*inc%80]=raw[20:180].reshape(2,2,40).transpose(0,2,1).reshape(2,80)
    y=raw[180:180+6*n].view(complex).reshape(3,n)
    bank=np.zeros((40,4,2,n),complex)
    pos=180+6*n
    for row in bank.reshape(-1,n):
        begin,length=map(int,raw[pos:pos+2])
        pos+=2
        row[begin:begin+length]=raw[pos:pos+2*length].view(complex)
        pos+=2*length
    ranked=raw[pos+1:].reshape(int(raw[pos]),2)
    return SimpleNamespace(seed=seed,y=y,bank=bank,start=start,guard=guard,step=step,
        initial=initial,stock=int(base[9]),union=winner,truth=int(raw[19]),
        soft=soft,ranked=ranked,base=base,full=raw[:19])


def bits(word):
    return (int(word)>>np.arange(40))&1


def matrix(z,word):
    d=digits(bits(word)[None])[0]
    return z.bank[np.arange(40),d].sum(0).T


def fit(z,X):
    # Independent segment fits reproducing the ordinary C++ waveform metric.
    energy=(abs(z.y)**2).sum(1)
    loss=np.zeros(3)
    for k in range(0,len(X),z.step):
        x=X[k:k+z.step]
        y=z.y[:,k:k+z.step].T
        gain=np.linalg.lstsq(x,y,rcond=None)[0]
        loss+=(abs(y-x@gain)**2).sum(0)
    return 1-loss/energy


def validate(z,X,columns=1,width=1,phase=0):
    # Held-out groups of consecutive Walsh symbols, bounded by the block.
    # Train from the two nearest intervals on each available side with the
    # original guard. Return normalized error per evaluated interval.
    y=z.y[1]
    k=np.arange(len(y))
    x=X[:,:columns]
    parts=np.zeros(40)
    for j in range(-phase,40,width):
        a,b=max(j,0),min(j+width,40)
        lo,hi=a*64-z.start,b*64-z.start
        use=(k>=lo-128)&(k<hi+128)&((k<lo-z.guard)|(k>=hi+z.guard))
        gain,_,rank,_=np.linalg.lstsq(x[use],y[use],rcond=None)
        assert rank==columns
        for i in range(a,b):
            sl=slice(max(0,64*i-z.start),max(0,64*(i+1)-z.start))
            parts[i]=np.sum(abs(y[sl]-x[sl]@gain)**2)
    return parts/np.vdot(y,y).real


def passes(z):
    lists=[]
    for ll in z.soft:
        rows=generated(ll.reshape(40,2))[0]
        lists.append(rows@(1<<np.arange(40)))
    assert set(np.concatenate(lists))|{z.initial}==set(z.ranked[:,0].astype(int))
    return lists


def audit(z):
    lists=passes(z)
    truth=bits(z.truth)
    print(z.seed,'block',int(z.full[1]),'symbol',int(z.full[0]),'ranked',len(z.ranked))
    for i,ll in enumerate(z.soft):
        r=count(truth,ll)
        overtaken,last,ranks,diff,gap=trace(truth,ll)
        assert min(25,r)==min(25,ranks[-1])
        assert (r<=24)==(z.truth in lists[i])
        print('pass',i,'rank',r,'first overtake',overtaken,'last step',last,'prefix rank',ranks[-1])
        if overtaken is not None:
            first(truth,ll,z.soft[1-i])
    for arm in (z.base,z.full):
        parents=arm[11:19].astype(int)
        print('nearest parent to truth',min((int(w)^z.truth).bit_count() for w in parents),
              'distance of winner from parents',[(int(w)^int(arm[9])).bit_count() for w in parents])
    print('word, errors, membership, ordinary max, center single fit, dual CV, direct CV, direct widths 2/4/10')
    for name in ['initial','stock','union','truth']:
        w=getattr(z,name)
        X=matrix(z,w)
        score=fit(z,X).max()
        for arm in (z.base,z.full):
            if w==int(arm[9]):
                assert abs(score-arm[10])<1e-10
        dual=validate(z,X,2)
        np.testing.assert_allclose(dual,held(X,X,z.y[1],z.start,64,z.guard),atol=1e-12,rtol=0)
        values=[score,fit(z,X[:,:1])[1],1-dual.sum()]
        values.extend(1-validate(z,X,1,m).sum() for m in [1,2,4,10])
        print(name,(w^z.truth).bit_count(),[int(w in u) for u in lists],np.round(values,7).tolist(),
              'base entries ahead',int((z.ranked[:,1]>score+1e-10).sum()),flush=True)


if __name__=='__main__':
    for n in focus:
        audit(read(n))
