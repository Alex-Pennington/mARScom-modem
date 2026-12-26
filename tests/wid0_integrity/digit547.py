# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional proposal diagnostic, no admission or EOM changes.
Test the same union under max-log and joint digit scores. Require at
least one stable exact gain with no lost exact, stable wrong, or null.
"""
from time import process_time
from support547 import (prepare, pairs, archive, baseline, reference, replay,
                        sample, generate, predict, np, closed, digits)

SEEDS = {5350501:5471001,5410501:5471003,5411503:5471005}


def objectives(q, d):
    # Decompose the digit table into constant, two main effects, interaction.
    a,b,c,e = q.T
    high = 1-2*(d//2)
    low = 1-2*(d%2)
    scale = (a+b+c+e)/4
    main = high*(a+b-c-e)/4 + low*(a-b+c-e)/4
    interaction = high*low*(a-b-c+e)/4
    joint = q[np.arange(40),d]
    np.testing.assert_allclose(scale+main+interaction,joint,atol=1e-8,rtol=0)
    reduced = (high*(np.maximum(a,b)-np.maximum(c,e)) +
               low*(np.maximum(a,c)-np.maximum(b,e)))/2
    return reduced,main,joint


def test(p, hist, grid, null=False):
    bank,_,freq,rot,prior = hist
    old = np.unique(np.concatenate(baseline(p,hist,grid)))
    q = [predict(z,grid[j]*rot,freq,prior)[0]
         for j,(z,_,_) in zip((1,0,2),bank)]
    lists = [closed(row) for row in q]
    pool = np.unique(np.concatenate([old]+[row[0] for row in lists]))
    d = digits((pool[:,None]>>np.arange(40))&1)
    values = np.array([objectives(row,d) for row in q])
    winners = values.sum(3).argmax(2)
    assert np.array_equal(pool[winners[:,0]], [row[1] for row in lists])
    decisions = []
    for method,idx in enumerate(winners.T):
        if len(set(idx))!=1:
            decisions.append(('split',None))
            continue
        k = idx[0]
        diff = values[:,method,k:k+1]-np.delete(values[:,method],k,axis=1)
        worst = (diff.sum(2)-np.maximum(0,diff.max(2))).min()
        decisions.append(('stable' if worst>1e-7 else 'fragile',int(pool[k])))
    # Attach offline truth only after selection. Noise has no payload.
    truth = None if null else reference(p.seed,p.block)
    def errors(w):
        return None if null or w is None else (int(w)^truth).bit_count()
    print('coverage',None if null else [truth in old,truth in pool],
          'center',[errors(pool[k]) for k in winners[0]],
          'agreement',[(label,errors(w)) for label,w in decisions],flush=True)
    if not null and truth in pool:
        k = np.flatnonzero(pool==truth).item()
        j = winners[0,0]
        if k != j:
            gap = (values[0,:,k]-values[0,:,j]).sum(1)
            print('center truth vs max-log winner, reduced/main/joint',gap.round(4),flush=True)


def run():
    prepare()
    for p in pairs():
        if p.seed not in SEEDS:
            continue
        hist = archive(p)
        assert hist is not None
        _,_,sd,g,f,t = replay(p)
        first = SEEDS[p.seed]
        draws = [first,first+1]
        if p.seed==5410501:
            draws.insert(0,5464003)
        for number, wave in zip(draws,generate(draws)[1]):
            noise = sd*10**.1*sample(wave,f,t)
            start = process_time()
            print(p.seed,number,'signal',flush=True)
            test(p,hist,g[0]+noise)
            if number>=5471001:
                print(number,'noise',flush=True)
                test(p,hist,noise,True)
            print('CPU s',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
