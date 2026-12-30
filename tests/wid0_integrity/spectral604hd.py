# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen spectral score, with four fresh inputs separate from earlier checks."""
from pathlib import Path
import frames604fy as fy
from power604hc import frozen,samples,spectrum,h,np,distance

FRESH=[(1,[4800326,-5,75,20,0.5,-6,450,2550,'dual']),
       (1,[4808144,-5,75,20,2,0,450,2550,'dual']),
       (2,[4903911,-5,-75,-20,1,-6,300,2350,'dual']),
       (2,[4903925,-5,-75,-20,2,-6,300,2700,'dual'])]


def decision(scores):
    if not scores:
        return None
    if not all(np.isfinite(s) for s in scores.values()):
        raise ValueError('nonfinite score')
    v=max(scores.values())
    top=[w for w in scores if v-scores[w]<=1e-8]
    return top[0] if len(top)==1 else None


def paired(scores):
    left,right=map(decision,scores)
    return left if left==right else None


def score(c,z,used):
    weights=frozen()
    base={w:float(h.score(w,z,used).sum()) for w in c}
    new={w:float(spectrum(samples(w,z,used))@weights) for w in c}
    return base,new


def evaluate(seed,r):
    t,opts,c,corr,used,raw=r
    assert c==fy.u.pools(opts)['shared']
    arms=list(zip(score(c,corr,used),score(c,raw,used)))
    result=[]
    for name,arm in zip(['base','power'],arms):
        chosen=paired(arm)
        errors=[None if w is None else distance(t,w) for w in map(decision,arm)]
        ranks=[None if t not in view else 1+sum(s>view[t]+1e-8 for s in view.values())
               for view in arm]
        status=('abstain' if chosen is None else 'exact' if chosen==t else 'wrong')
        if len(c)==1:
            assert chosen==next(iter(c))
        print(seed,name,'shared',len(c),'votes',c[t],'ranks',ranks,'errors',errors,
              'joint',status,flush=True)
        result.append(chosen)
    return tuple(result)


def fresh(callback):
    f=fy.f
    archive={}
    if len(f.a.sys.argv)>1:
        root,seen=map(Path,f.a.sys.argv[1:])
        excluded=set(map(int,seen.read_text().split()))
        archive,panel=f.choose(root,excluded,'604hd',1)
        assert panel==FRESH and excluded.isdisjoint({v[0] for _,v in FRESH})
    wrong={v[0] for _,v in FRESH[::2]}
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',fy.dual),patch(f,'WRONG',wrong):
        f.run(archive,FRESH,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if fy.f.a.sys.argv[1:]==['--earlier']:
        fy.f.a.sys.argv.pop()
        fy.report(evaluate)
    else:
        fresh(evaluate)
