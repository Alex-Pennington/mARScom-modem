# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the gain lead with wider, nested sets on fixed 604hd inputs."""
from training604he import FRESH,fresh,decode,edits,score,h,np,distance,EPS
from union604fv import pools

STEPS=('shared','union','replays','training')


def nested(target,options,replays):
    p=pools(options)
    words={target}
    for group in (p['shared'],p['union'],replays,[w for w,_,_ in options]):
        words=words.union(group)
        yield words


def margins(target,groups,values):
    prior=set()
    for group in groups:
        if target not in group or not prior.issubset(group):
            raise ValueError('expected nested sets containing reference')
        rivals=sorted(group-{target})
        top=max(rivals,key=values.get) if rivals else None
        delta=np.array([values[target]-values[x] for x in rivals])
        if not np.isfinite(delta).all():
            raise ValueError('nonfinite margin')
        yield (len(rivals),int((delta < -EPS).sum()),int((abs(delta)<=EPS).sum()),
               round(float(delta.min()),6) if rivals else None,
               None if top is None else distance(target,top),top in group-prior)
        prior=group


def gain(word,z,used):
    # Equivalent energy reduction form, with the mask applied after fitting.
    x=z[np.arange(40),:,h.labels(word)]
    g=h.weights()@x
    return float((used*(abs(x)**2-abs(x-g)**2)).sum())


def evaluate(seed,record):
    t,opts,shared,corr,used,raw=record
    ref=[t]+edits(t)
    outputs=[[decode(w,z,used) for w in ref] for z in (corr,raw)]
    groups=list(nested(t,opts,set(outputs[0]+outputs[1])))
    assert groups[0]==set(shared)|{t}
    assert len({w for w,_,_ in opts})==1536
    defeating=[]
    for j,z in enumerate((corr,raw)):
        values={w:gain(w,z,used) for w in groups[-1]}
        base,_=score(groups[0],z,used)
        assert max(abs(v-values[w]) for w,v in base.items())<EPS
        rows=list(margins(t,groups,values))
        defeating.append({w for w in groups[1] if values[w]>values[t]+EPS})
        print(seed,'flat' if j else 'native','rivals ahead tied gap leader-errors new-leader')
        for name,row in zip(STEPS,rows):
            print(name,*row)
        print('exact-training winner in shared,union and its gap',
              outputs[j][0] in shared,outputs[j][0] in groups[1],
              round(values[t]-values[outputs[j][0]],6),flush=True)

    support=pools(opts)
    for w in sorted(set.union(*defeating)):
        print('beats in',sum(w in d for d in defeating),'errors',distance(t,w),
              'native flat shared votes',[support[k][w] for k in ('native','flat','shared')],
              'indices',[i for i,(_,x,y) in enumerate(opts) if w in (x,y)][:10])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fresh(evaluate)
