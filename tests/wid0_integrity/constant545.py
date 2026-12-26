# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the pair-specific constant-gain result against the full union.
No lag tuning. Require all models to survive at every observed spacing.
Stop after the first failing clip. Never advance the parser.
"""
from delay545 import CASES, freeze, np, reference, compare
from order545 import intervals, weights, pair_scores


def constant(m,words,f):
    # Keep the shared model and process at most 16 candidates per solve.
    chunks = [g[1][...,[0,3,6],:][...,[0,3,6]] for g in intervals(m,words,f,.001,True)]
    op = weights()
    def train(g):
        n = len(g)
        b = g.reshape(n,160,9).transpose(1,0,2).reshape(160,-1)
        z = (op@b).reshape(40,40,n,3,3).transpose(2,0,1,3,4)
        return np.linalg.solve(z[...,:2,:2],z[...,:2,2:])
    shared = train(chunks[-1][-1:])
    chunks[-1] = chunks[-1][:-1]
    scale = 1000/chunks[0][0,:,0,2,2].real.sum()
    nominal,full = [],[]
    for g in chunks:
        if not len(g):
            continue
        own = train(g)
        loss = []
        for x in (np.broadcast_to(shared,own.shape),own,(shared+own)/2):
            q = np.concatenate((x,-np.ones_like(x[...,:1,:])),axis=-2)
            loss.append((q.conj()*(g[:,:,0,None]@q)).sum((-2,-1)).real)
        v = np.stack(loss)*scale
        diag = v.diagonal(axis1=2,axis2=3)
        nominal.append(diag)
        full.append(v.sum(2)-diag)
    return np.concatenate(nominal,1),np.concatenate(full,1)


def audit(s,i,seed):
    models,pools,words,f,d = freeze(s,i,seed)
    j = np.flatnonzero(words==reference(s,i)).item()
    stable = True
    for lag,m in models.items():
        v,full = constant(m,words,f)
        score,drop,refit,(a,l,k) = compare(v,full,j)
        check = pair_scores(m,words[[j,l]],f,0)
        gap = v[:,l]-v[:,j]
        np.testing.assert_allclose(check,np.column_stack((score[:,l],score[:,l,None]-gap,
                                                          refit[:,l])),atol=1e-8,rtol=0)
        worst = np.array([score.min(),drop.min(),refit.min()])
        stable &= bool(np.all(worst>1e-7))
        print(seed,lag,'rank',((score<0).sum(1)+1).tolist(),'minima',np.round(worst,5),
              'worst refit model,interval,errors',int(a),int(k),int(words[l]^words[j]).bit_count(),
              flush=True)
    return stable


if __name__=='__main__':
    for case in CASES:
        if not audit(*case):
            print('reject on',case[-1])
            break
