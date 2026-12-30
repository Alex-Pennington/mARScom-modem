# SPDX-License-Identifier: GPL-3.0-or-later
"""Can unused offsets resolve a shared list without discarding stable words?"""
import subtract604gr as gr
from subtract604gr import np,h,variants,shared,intersection,Counter,report,Path,TemporaryDirectory


def complement(masks,i):
    if not 1<=i<=9:
        raise ValueError('bad selected index')
    return ~masks[[0,i,i+9]].astype(bool).any(axis=0)


def choose(scores):
    if not scores:
        return set()
    if not np.isfinite(list(scores.values())).all():
        raise ValueError('nonfinite verification score')
    best=max(scores.values())
    return {word for word,s in scores.items() if best-s<=1e-8}


def analysis(seed,record,words):
    target,_,_,corr,used,raw=record
    masks=variants(used)
    stats=Counter()
    for i in range(1,10):
        candidates=intersection(shared(words[:,:,i]),[corr,raw],masks[i])
        unused=complement(masks,i)
        winners=[]
        gaps=[]
        for z in [corr,raw]:
            scores={w:float(h.score(w,z,unused).sum()) for w in candidates}
            winners.append(choose(scores))
            if target in candidates and len(candidates)>1:
                gaps.append(scores[target]-max(s for w,s in scores.items() if w!=target))
        same=len(winners[0])==1 and winners[0]==winners[1]
        exact=same and target in winners[0]
        if len(candidates)==1:
            assert same
        stats['absent']+=int(target not in candidates)
        size='empty' if not candidates else 'one' if len(candidates)==1 else 'many'
        outcome='correct' if exact else 'wrong' if same else 'abstain'
        stats[size+' '+outcome]+=1
        if gaps:
            print(seed,gr.gp.TRIPLES[i-1],len(candidates),np.round(gaps,5).tolist(),outcome)
    print(seed,dict(stats))
    return stats


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as work:
        exe=Path(work)/'closed'
        gr.build(exe)
        totals=Counter()
        def run(seed,record):
            if seed==4801966:
                analysis(seed,record,gr.aq.replay(record,exe))
            else:
                totals.update(analysis(seed,record,gr.sample(record,exe)))
        report(run)
        print('controls',dict(totals))
