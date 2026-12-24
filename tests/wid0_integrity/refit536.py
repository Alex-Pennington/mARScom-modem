# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc candidate-conditioned gain test. Never release a decision."""
from time import process_time
from transfer536 import (matrix, times, estimate_gains, fixed, digits, np, block,
                         ROOT, union, read, estimate, translate, grid, BANDS,
                         word, unpack, json, EPS, context)
from confirm536 import held
from rank535 import quadratic
from mix535 import probe, outcome


def fit(z,w,width):
    sample = z.start+np.arange(z.y.shape[1])
    t = times(z)
    x = matrix(z,w)
    g = np.full((2,3,len(sample)),np.nan,complex)
    for i in range(0,40,width):
        lo,hi = 64*i,64*(i+width)
        train = (sample<lo-z.guard)|(sample>=hi+z.guard)
        test = (sample>=lo)&(sample<hi)
        g[:,:,test] = estimate_gains(x[train],z.y[:,train],t[train],t[test],2)
    assert np.isfinite(g).all()
    return g


def refits(grid, candidates, width):
    """Use sufficient statistics over disjoint symbol segments for fast refits."""
    n = grid.y.shape[1]
    support = np.arange(n) + grid.start
    basis = np.polynomial.legendre.legvander((support+.5)/1280-1, 2)
    assert width in (1,4)
    lo = np.arange(0,40,width)*64
    hi = lo+64*width
    # Store whole-symbol and adjacent guard contributions. The same three
    # observation columns yield early, center and late predictions.
    cuts = []
    for bank in grid.bank:
        active = np.flatnonzero((bank != 0).any((0, 1)))
        cuts.append(slice(active[0], active[-1]+1))
    def bounds(left, right):
        return [slice(max(0, int(a-grid.start)), max(0, int(b-grid.start)))
                for a, b in zip(left, right)]
    tests = bounds(lo, hi)
    left_guard = bounds(lo-grid.guard, lo)
    right_guard = bounds(hi, hi+grid.guard)
    assert sum(len(support[sl]) for sl in tests) == n
    energy = (abs(grid.y)**2).sum(1)
    encoded = digits((candidates[:, None] >> np.arange(40)) & 1)
    values = []
    for start in range(0, len(candidates), 48):
        group = encoded[start:start+48]
        x = np.zeros((len(group), 2, n), complex)
        for i, sl in enumerate(cuts):
            x[:, :, sl] += grid.bank[i, group[:, i], :, sl]
        design = (x[:, :, :, None]*basis).transpose(0, 1, 3, 2).reshape(len(group), 6, n)
        def stats(parts):
            result = np.empty((len(group), len(lo), 6, 9), complex)
            for i, sl in enumerate(parts):
                a = design[:, :, sl]
                result[:, i, :, :6] = a.conj() @ a.transpose(0, 2, 1)
                result[:, i, :, 6:] = a.conj() @ grid.y[:, sl].T
            return result
        test = stats(tests)
        omit = test + stats(left_guard) + stats(right_guard)
        train = test.sum(1,keepdims=True)-omit
        coef = np.linalg.solve(train[:,:,:,:6],train[:,:,:,6:])
        delta = 2*test[:,:,:,6:]-test[:,:,:,:6]@coef
        values.append((coef.conj()*delta).real.sum((1,2))/energy)
    v = np.vstack(values)
    for k in set(np.argsort(-v,axis=0)[:2].ravel()) | {0,len(v)//2,len(v)-1}:
        x = matrix(grid,candidates[k])
        g = fit(grid,candidates[k],width)
        pred = np.einsum('np,ptn->tn',x,g)
        direct = 1-(abs(grid.y-pred)**2).sum(1)/energy
        np.testing.assert_allclose(v[k],direct,atol=1e-10,rtol=0)
    return v


def compare(s,i):
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    if s==5350502:
        _,band,pair,_,base,_,z,_ = context(s,i)
    else:
        band,pair,base,z = BANDS[b],(-11,-10),block(s,i)[1],grid(s,i,ROOT,'stock')
    assert min(pair)<=d<=max(pair)
    words = union(z,base,band,r.frequency,pair)
    z = translate(z,band,r.frequency,d)
    start = process_time()
    q = quadratic(z,words)
    pick = int(words[q[:,1].argmax()])
    v = np.column_stack([q,refits(z,words,1),refits(z,words,4)])
    elapsed = process_time()-start
    common = fixed(z,words,held(z,4))
    # Compare the central quadratic winner to the late shared-fit winner.
    rival = int(words[common[:,2].argmax()])
    if rival!=pick:
        for label,w in [('center',pick),('late',rival)]:
            scores = fixed(z,np.array([pick,rival]),fit(z,w,4))
            print(s,label,'conditional gap',np.round(1000*(scores[0]-scores[1]),4),flush=True)
    p = ROOT/str(s)
    if s==5360502:
        stock = json.loads((p/'receiver').read_text())[4][0]
        assert not stock[2] and stock[4]==i
        out,why = probe(s,stock,{i:pick})
        label,errors = outcome(out,(p/'reference').read_text(),'dual')
        print('behind veto',label,out[3],out[4],why,sum(errors),flush=True)
    truth = word(unpack((p/'reference').read_text())[40*i:40*i+40])
    print(s,i,d,len(words),'cpu',round(elapsed,3),'winner errors',
          [int(w^truth).bit_count() for w in words[v.argmax(0)]],
          'late rival error',int(rival^truth).bit_count(),flush=True)
    if truth in words:
        gap = v[words==truth][0]-v[words!=truth].max(0)
        print('truth ranks',1+(v>v[words==truth]+EPS).sum(0),
              'margin',np.round(1000*gap,4),flush=True)


if __name__=='__main__':
    for case in [(5360502,9),(5360503,2),(5350502,5)]:
        compare(*case)
