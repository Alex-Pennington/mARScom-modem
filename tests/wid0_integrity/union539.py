# SPDX-License-Identifier: GPL-3.0-or-later
"""Test pairwise guarded gains against full compact lists post hoc."""
from compact539 import np, ROOT, paths, project532, patch, grid, block, unpack, matrix
from guarded539 import predict, word
from refit536 import digits
from phase537 import estimate, read, BANDS, shifted


def losses(z,words,radius):
    # Prefix sums of the 2x2 Gram system and RHS across sample intervals.
    y = z.y[1]
    n = len(y)
    k = np.arange(40)*64-z.start
    stop = k+64
    def span(a,b):
        return prefix[:,np.clip(b,0,n)]-prefix[:,np.clip(a,0,n)]
    encoded = digits((words[:,None]>>np.arange(40))&1)
    slices = []
    for row in z.bank:
        active = np.flatnonzero(row.any((0,1)))
        slices.append(slice(active[0],active[-1]+1))
    result = []
    for start in range(0,len(words),32):
        group = encoded[start:start+32]
        x = np.zeros((len(group),2,n),complex)
        for j,sl in enumerate(slices):
            x[:,:,sl] += z.bank[j,group[:,j],:,sl]
        a = x.transpose(0,2,1)
        b = np.concatenate((a,np.broadcast_to(y,(len(group),n))[:,:,None]),axis=2)
        prefix = np.zeros((len(group),n+1,2,3),complex)
        np.cumsum(a.conj()[:,:,:,None]*b[:,:,None,:],axis=1,out=prefix[:,1:])
        train = span(k-radius*64,k-z.guard)+span(stop+z.guard,stop+64*radius)
        g = np.linalg.solve(train[:,:,:,:2],train[:,:,:,2:])
        hold = span(k,stop)
        delta = hold[:,:,:,:2]@g-2*hold[:,:,:,2:]
        result.append((g.conj()*delta).sum((2,3)).real)
    loss = np.vstack(result)
    energy = np.add.reduceat(abs(y)**2,np.maximum(0,k))
    loss += energy
    for i in {0,len(words)-1,loss.sum(1).argmin()}:
        direct = predict(z,matrix(z,words[i]),radius,0)[:,1]
        np.testing.assert_allclose(loss[i],direct,rtol=0,atol=1e-8)
    return loss*1000/energy.sum()


def inspect(s,indices):
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    for i in indices:
        z = grid(s,i,ROOT,'stock')
        assert z.lag
        base = block(s,i)[1]
        models = [shifted(z,BANDS[b],r.frequency,d,j-1) for j in range(3)]
        with patch.object(project532,'paths',lambda q,n:paths(q,2)):
            pools = [project532.project(m,j)[0] for j,m in enumerate(models)]
            pools.extend(project532.project(z,j)[0] for j in range(3))
        words = np.unique(np.concatenate(pools+[np.array(base)]))
        values = [losses(m,words,radius) for m in (z,models[1]) for radius in (2,3,5)]
        truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
        print(s,i,len(words),'present',truth in words,'top errors',
              [int(words[v.sum(1).argmin()]^truth).bit_count() for v in values],flush=True)
        if truth in words:
            gaps = [v[words!=truth]-v[words==truth] for v in values]
            print('lead',np.round([g.sum(1).min() for g in gaps],3),
                  'after deletion',np.round([(g.sum(1)-g.max(1)).min() for g in gaps],3),flush=True)


if __name__=='__main__':
    for case in [(5390504,(2,3)),(5390502,(2,3)),(5350501,(4,5)),
                 (5390505,(4,)),(5390506,(4,)),(5370503,(3,4))]:
        inspect(*case)
