# SPDX-License-Identifier: GPL-3.0-or-later
"""A shared weighting must satisfy every block's rival inequalities at once."""
from static604bc import combinations,np,Path,sys,data,rivals,direct,score,solve


def stack(rows):
    matrices = []
    witnesses = []
    for seed,j,corr,used,words,t in rows:
        pool = rivals(corr,used,words,t)
        ref = direct(corr,t)
        # Only one positive scale per block. Column scaling would change
        # the meaning of a common weight vector across blocks.
        matrices.append((score(corr,pool)-ref)/ref.mean())
        witnesses.extend((seed,corr,v,t) for v in pool)
    return np.vstack(matrices),witnesses


def evaluate(rows):
    d,items = stack(rows)
    mix,w,lo,hi = solve(d)
    assert np.isclose(w.sum(),1) and np.isclose(mix.sum(),1)
    # Round the sparse witness, then re-evaluate every finger by direct sums.
    counts = np.rint(1e7*mix).astype(int)
    witness = np.zeros(d.shape[1])
    by_seed = {}
    for k in np.flatnonzero(counts):
        seed,corr,v,t = items[k]
        ref = direct(corr,t)
        witness += counts[k]*(direct(corr,v)-ref)/ref.mean()
        by_seed[seed] = by_seed.get(seed,0)+1
    lower = witness.min()/counts.sum()
    assert lower<=hi+1e-10 and abs(lower-lo)<1e-5
    print([r[0] for r in rows],round(float(lower),7),round(float(hi),7),by_seed,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    rows = list(data(Path(sys.argv[1])))
    for pair in combinations(rows[:3],2):
        evaluate(pair)
    for group in (rows[:3],rows[3:],rows):
        evaluate(group)
