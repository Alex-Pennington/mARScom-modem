# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare direct Walsh symbol and bitwise max-log metrics on the same gain fit."""
from teacher604gd import controls,decode,rake,closed,np,h,f,report


def matched(corr,used,labels):
    d=np.arange(40)
    kernel=np.maximum(0,9-abs(d[:,None]-d))
    np.fill_diagonal(kernel,0)
    gain=(kernel@corr[d,:,labels])/kernel.sum(axis=1)[:,None]
    return np.einsum('ijd,ij->id',corr,(used*gain).conj()).real


def soft_bits(metric):
    return np.stack([metric[:,:2].max(axis=1)-metric[:,2:].max(axis=1),
                     metric[:,::2].max(axis=1)-metric[:,1::2].max(axis=1)],axis=1)


def compare(metric,soft,x,y):
    d=np.arange(len(metric))
    signs=np.array([[1,1],[1,-1],[-1,1],[-1,-1]])
    symbol=metric[d,x]-metric[d,y]
    bit=((signs[x]-signs[y])*soft).sum(axis=1)
    return symbol,bit


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    labels=h.labels(target)
    winners=[]
    for index,(name,obs) in enumerate([('native',corr),('flat',raw)],1):
        for row in controls(target,options):
            assert decode(row[0],obs,used)==row[index]
        metric=matched(obs,used,labels)
        soft=soft_bits(metric)
        np.testing.assert_allclose(soft.ravel(),rake(obs,used,labels),atol=1e-9,rtol=1e-12)
        output=np.packbits(closed(soft.ravel())).tobytes().hex()
        assert output==decode(target,obs,used)
        winners.append(output)
        a,b=compare(metric,soft,labels,h.labels(output))
        assert b.sum()<=1e-8
        if output==target:
            assert not a.any() and not b.any()
            print(seed,name,'same')
            continue
        print(seed,name,'distance',f.fr.t.distance(target,output))
        for kind,values in [('symbol',a),('bit',b)]:
            print(kind,float(values.sum()),values.reshape(4,10).sum(axis=1).tolist())
    print(seed,'equal outputs across frames',winners[0]==winners[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
