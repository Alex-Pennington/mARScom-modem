# SPDX-License-Identifier: GPL-3.0-or-later
"""Reference score diagnostics only. Never supply a candidate to the decoder."""
import frames604fy as fy
from frames604fy import f,u


def rivals(target,options):
    if len(target)!=10:
        raise ValueError('expected a 40-bit word')
    neighbours={f'{int(target,16)^(1<<i):010x}' for i in range(40)}
    return {'union':set(u.pools(options)['union'])-{target},
            'training':{x for x,_,_ in options}-{target},
            'neighbours':neighbours}


def grade(target,pool,scores):
    if target in pool:
        raise ValueError('reference inside rival pool')
    if not pool:
        return 0,0,None,None
    best=max(pool,key=lambda w:(scores[w],w))
    delta=scores[target]-scores[best]
    beats=sum(scores[x]>scores[target] for x in pool)
    ties=sum(scores[x]==scores[target] for x in pool)
    assert (delta>0)==(beats+ties==0)
    return beats,ties,delta,f.fr.t.distance(best,target)


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    f.fr.summarize(target,options)
    pools=rivals(target,options)
    assert len(pools['training']) in (1535,1536)
    assert len(pools['neighbours'])==40
    assert (target not in u.pools(options)['union'])==(seed==4801966)
    # Use a separate evaluation domain. No change to either proposal pool.
    domain={target}.union(*pools.values())
    for name,obs in [('native',corr),('flat',raw)]:
        for s,scores in fy.scores_for(domain,obs,used):
            for key,pool in pools.items():
                beats,ties,gap,dist=grade(target,pool,scores)
                print(seed,name,s,key,len(pool),beats,ties,
                      '-' if gap is None else f'{gap:.8f}',dist,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fy.report(evaluate)
