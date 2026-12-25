# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate passband matching on each complete native and expanded bank.
Keep original timing offsets and lag. Verify all archived parent scores
and final winners. Re-rank parents separately from changing leaf scores.
"""
from itertools import combinations
from rival541 import receiver,root,reference,shifted,np,fit,matrix
from audit525 import digits

CASES = [(5411503,5),(4806902,2),(5390504,3),(5410501,4),(5411501,8)]
MASKS = np.array([sum(1<<j for j in ix) for size in (1,2)
                  for ix in combinations(range(40),size)],dtype=np.int64)


def evaluate(model,words):
    # Each 96-sample segment sees only a few neighboring template rows.
    # Cache local Gram and matched-filter terms once per segment.
    obs = model.y
    denom = np.sum(abs(obs)**2,axis=1)
    digit = digits((words[:,None]>>np.arange(40))&1)
    total = np.zeros((len(words),3))
    for k in range(0,obs.shape[1],96):
        sl = slice(k,k+96)
        block = model.bank[:,:,:,sl]
        active = np.flatnonzero(block.any((1,2,3)))
        idx = digit[:,active]+4*np.arange(len(active))
        a,b = block[active].reshape(-1,2,96).transpose(1,0,2)
        def gram(x,y):
            lookup = x.conj()@y.T
            return lookup[idx[:,:,None],idx[:,None,:]].sum((1,2))[:,None]
        aa,bb,ab = gram(a,a).real,gram(b,b).real,gram(a,b)
        det = aa*bb-abs(ab)**2
        assert np.all(det>0)
        ay,by = [(x.conj()@obs[:,sl].T)[idx].sum(1) for x in (a,b)]
        total += (bb*abs(ay)**2+aa*abs(by)**2-2*(ay.conj()*ab*by).real)/det
    values = total/denom
    for j in {0,len(words)-1,values.max(1).argmax()}:
        np.testing.assert_allclose(values[j],fit(model,matrix(model,words[j])),atol=1e-10,rtol=0)
    return values.max(1)


def leaves(parents):
    return np.unique(np.r_[parents, (parents[:8,None]^MASKS).ravel()])


def test(s,i):
    z,base,band,d,f = receiver(s,i)
    adapted = shifted(z,band,f,z.lag,0)
    banks = [np.fromfile(root/str(s)/f'bank.{name}.{i}').reshape(-1,2) for name in ('native','wide')]
    assert int(banks[0][1,0])==base[2]
    a,b = [bank[2:,0].astype(np.int64) for bank in banks]
    parents = np.unique(np.r_[a,b])
    p = evaluate(adapted,parents)
    def reorder(x):
        return x[np.lexsort((x,p[np.searchsorted(parents,x)]))[::-1]]
    pools = [leaves(q) for q in (a,b,reorder(a),reorder(b))]
    words = np.unique(np.concatenate(pools))
    native = evaluate(z,words)
    shaped = evaluate(adapted,words)
    def best(pool,v):
        q = v[np.searchsorted(words,pool)]
        return int(pool[np.lexsort((pool,q))[-1]])
    for bank,pool in zip(banks,pools):
        np.testing.assert_allclose(native[np.searchsorted(words,bank[:,0].astype(int))],
                                   bank[:,1],rtol=0,atol=1e-10)
        assert best(pool,native)==int(bank[1,0])
    winners = [[best(pools[j],native),best(pools[j],shaped),
                best(pools[j+2],native),best(pools[j+2],shaped)] for j in (0,1)]
    truth = reference(s,i)
    print(s,i,'errors by bank (stock, filter score, filter shortlist, both)',
          [[int(w^truth).bit_count() for w in row] for row in winners],
          'truth listed',[int(truth in pool) for pool in pools],flush=True)


if __name__=='__main__':
    for case in CASES:
        test(*case)
