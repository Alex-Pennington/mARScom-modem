# SPDX-License-Identifier: GPL-3.0-or-later
"""Six independent noise draws per lock, conditional on original lists.
Within a lock reuse draws for all four lists and both timings and origins.
No new receiver decisions. Compare old/fresh, fresh/old and fresh/fresh."""
import numpy as np
from time import process_time
import resource
from fold522 import cache, targets, capture, inputs, shift, offsets, modes, partition
from noise518 import root, build, generate, lock, at


def observations(t,z,adj,i,first):
    pos,freq = lock(t,i,z,adj)
    bank = at(generate([t[2],*range(first,first+6)]),pos,freq)
    old = z.y[1]-z.y[3]
    scale = np.linalg.norm(old)/np.linalg.norm(bank[0])
    mismatch = np.max(abs(old-scale*bank[0]))
    assert mismatch<1e-8
    print('lock',t[2],first,'error',mismatch,flush=True)
    return z.y[3]+scale*bank[1:]


def projections(v,A,obs):
    # Project all 160 templates once for each timing, then sum the 40
    # selected rows per candidate. Include full template tails.
    edges = np.clip(v.lo,0,v.count)
    phi = modes(v)
    return np.stack([np.add.reduceat(A.conj()*(row.conj()*obs[:,None,:]),
                                     edges,axis=2).transpose(1,2,0)
                     for row in phi],axis=2)


def evaluate(path,blocks):
    with np.load(path) as z:
        G,B,penalty,d = (z[k] for k in ('G','B','penalty','d'))
        truth = int(z['truth'])
        errors = z['errors']
    totals = np.zeros((2,len(G),3,6))
    for start in range(0,len(G),96):
        part = slice(start,start+96)
        design = np.zeros((len(d[part]),160))
        design[np.arange(len(design))[:,None],4*np.arange(40)+d[part]] = 1
        P = (design@blocks.reshape(160,-1)).reshape(len(design),40,3,-1)
        np.testing.assert_allclose(P[:,:,:,:2],B[part],atol=1e-10,rtol=0)
        for idx,origin in enumerate((0,5)):
            for train,test in partition(origin):
                gram = G[part][:,train].sum(1)+penalty*np.eye(3)
                fits = np.linalg.solve(gram,P[:,train].sum(1))
                adjoint = fits.conj().transpose(0,2,1)
                cross = 2*(adjoint@P[:,test].sum(1)).real
                cost = (adjoint@G[part][:,test].sum(1)@fits).real.diagonal(axis1=1,axis2=2)
                totals[idx,part,0] += cross[:,0,2:]-cost[:,0,None]
                totals[idx,part,1] += cross[:,2:,0]-cost[:,2:]
                totals[idx,part,2] += cross[:,2:,2:].diagonal(axis1=1,axis2=2)-cost[:,2:]
    ranks = 1+(totals>totals[:,truth:truth+1]).sum(1)
    assert np.array_equal(ranks==1,errors[totals.argmax(1)]==0)
    print(path.stem,ranks.tolist(),flush=True)


if __name__=='__main__':
    if not (root/'noise').exists():
        build()
    begin = process_time()
    for idx,(t,i) in enumerate(targets):
        z,adj = capture(t,i)
        obs = observations(t,z,adj,i,5220001+10*idx)
        v = inputs(z)
        bank = shift(v)
        for timing,k in zip(('mid','prev'),offsets(v,adj,bank)[1:]):
            blocks = projections(v,bank(k),np.vstack([z.y[[1,3]],obs]))
            paths = sorted(cache.glob(f'{t[2]}*-{timing}.npz'))
            assert len(paths)==(4 if idx==0 else 1)
            for path in paths:
                evaluate(path,blocks)
    print('CPU s, peak KiB',process_time()-begin,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
