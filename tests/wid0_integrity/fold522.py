# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross noisy/clean gain training and evaluation on fixed candidate lists.
Columns NN, NC, CN, CC name the training and evaluation observations.
The clean channel and constraints are diagnostic only."""
from pathlib import Path
from time import process_time
import resource
import numpy as np
from force521 import regenerate, inputs
from pairs521 import targets, capture, read, payloads
from predict517 import shift, offsets, rank, modes, words

constraints = ([27,38],[29,38],[15,28,38],[23,28,38])
cache = Path('fold522-private')


def partition(origin, width=10, guard=1):
    bins = np.arange(40)
    coverage = np.zeros(40,int)
    for left in range(-origin,40,width):
        right = left+width
        train = (bins<left-guard)|(bins>=right+guard)
        test = (bins>=left)&(bins<right)
        assert train.any() and test.any() and not (train&test).any()
        coverage += test
        yield train,test
    assert np.all(coverage==1)


def stats(v,A,y):
    # X[j] is a candidate waveform times three smooth gain modes.
    # Reduce X*X and X*y by interval, without storing all design matrices.
    edges = np.clip(v.lo,0,v.count)
    assert edges[0]==0 and np.all(np.diff(edges)>0)
    phi = modes(v).T
    outer = phi.conj()[:,:,None]*phi[:,None,:]
    G = np.empty((v.N,40,3,3),complex)
    B = np.empty((v.N,40,3,len(y)),complex)
    h = words(v)[:-1]
    for first in range(0,v.N,64):
        group = slice(first,first+64)
        wave = h[group]@A
        G[group] = np.add.reduceat((abs(wave)**2)[:,:,None,None]*outer,edges,axis=1)
        cross = wave.conj()[:,:,None]*phi.conj()
        B[group] = np.add.reduceat(cross[:,:,:,None]*y.T[:,None,:],edges,axis=1)
    return G,B


def scores(G,B,penalty,power,origin,width=10,guard=1):
    # The observed energy cancels between candidates on a fixed test set.
    out = np.empty((len(G),40,B.shape[-1],B.shape[-1]))
    for train,test in partition(origin,width,guard):
        gram = G[:,train].sum(1)+penalty*np.eye(3)
        fit = np.linalg.solve(gram,B[:,train].sum(1))
        adjoint = fit.conj().transpose(0,2,1)[:,None]
        cross = (adjoint@B[:,test]).real
        cost = (adjoint@(G[:,test]@fit[:,None])).real.diagonal(axis1=2,axis2=3)
        out[:,test] = (2*cross-cost[:,:,:,None])/power
    return out.reshape(len(G),40,-1)


def verify(v,A,y,penalty,power,rows,indices,origin):
    # Refit by augmented least squares and score actual time samples.
    bins = np.searchsorted(v.lo,np.arange(v.count),side='right')-1
    assert np.array_equal(np.unique(bins),np.arange(40))
    wave = words(v)[indices]@A
    for j,w in zip(indices,wave):
        X = w[:,None]*modes(v).T
        for train,test in partition(origin):
            keep = train[bins]
            D = np.vstack([X[keep],np.sqrt(penalty)*np.eye(3)])
            rhs = np.vstack([y[:,keep].T,np.zeros((3,2))])
            fit = np.linalg.lstsq(D,rhs,rcond=None)[0]
            for k in np.flatnonzero(test):
                scaled = y[:,bins==k]
                pred = (X[bins==k]@fit).T
                residual = scaled[None]-pred[:,None]
                direct = ((abs(scaled)**2).sum(1)-(abs(residual)**2).sum(2))/power
                np.testing.assert_allclose(rows[j,k],direct.ravel(),atol=1e-11,rtol=0)


def audit(t,i,cols):
    # capture checks the independently logged trace, including both complex
    # streams and the two-sample advance, against Grid at the same positions.
    z,adj = capture(t,i)
    v = inputs(z)
    if cols:
        v,hits,_ = regenerate(v,read(t,i),z.d[-1],cols)
        assert hits==[0,1]
    truth = np.flatnonzero((v.d[:-1]==z.d[-1]).all(1)).item()
    bits = payloads(v.d[:-1])
    errors = (bits!=bits[truth]).sum(1)
    y = z.y[[1,3]]
    power = np.vdot(y[0],y[0]).real
    bank = shift(v)
    for timing,k in zip(('mid','prev'),offsets(v,adj,bank)[1:]):
        A = bank(k)
        raw,_,penalty = rank(v,A,lambda x:x)
        G,B = stats(v,A,y)
        gain = np.linalg.solve(G.sum(1)+penalty*np.eye(3),B.sum(1))
        full = (gain.conj()*B.sum(1)).sum(1).real/power
        np.testing.assert_allclose(full[:,0],raw,atol=1e-10,rtol=0)
        name = '-'.join(map(str,[t[2],*cols,timing]))
        np.savez(cache/name,G=G,B=B,penalty=penalty,power=power,errors=errors,
                 truth=truth,full=full,d=v.d[:-1])
        print(name,'N',v.N,'full',((full>full[truth]).sum(0)+1).tolist(),flush=True)
        for origin in (0,5):
            rows = scores(G,B,penalty,power,origin)
            total = rows.sum(1)
            ranks = 1+(total>total[truth]).sum(0)
            total[truth] = -np.inf
            rivals = total.argmax(0)
            verify(v,A,y,penalty,power,rows,np.unique([truth,raw.argmax(),*rivals]),origin)
            diff = rows[truth]-rows[rivals,:,np.arange(4)].T
            gap = diff.sum(0)
            worst = diff[:,0].argmin()
            print(origin,'ranks',ranks.tolist(),'gap x1e4',np.round(gap*1e4,2).tolist(),
                  'rival errors',errors[rivals].tolist(),'NN worst',int(worst),
                  round(float(diff[worst,0]*1e4),2),flush=True)


if __name__=='__main__':
    cache.mkdir(mode=0o700)
    start = process_time()
    for t,i in targets:
        for cols in (constraints if (t,i)==targets[0] else [[]]):
            audit(t,i,cols)
    print('CPU s, peak KiB',process_time()-start,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
