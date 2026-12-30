# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer the first nine oracle examples to the original training proposals."""
from collections import Counter
from masks604go import np,gn,h,signs,matched,soft_bits,solve,decode,report

# Zero-based position and offset from the central finger. These are
# deterministic selections from 604go, fixed before changing training.
OFFSETS={
    15:(-6,-4,-3,1,4,7),
    16:(-6,-5,-4,-2,-1,2,5),
    17:(-6,-5,-2,-1,1,4,6),
    19:(-7,-2,-1,3,4,6),
    22:(-6,-5,-2,2,3,4,6),
    26:(-7,-6,-5,-4,1,2,3,4,5),
    27:(-4,-3,1,4,5),
    30:(-7,-4,5,6),
    34:(-7,-6,-5,-4,-3,-2,-1,1),
}
TRIPLES=((15,16,22),(16,17,19),(16,17,22),(16,19,22),(16,19,26),
         (16,22,26),(16,22,27),(16,22,30),(16,22,34))
OVERRIDES={
    ((16,17,22),22):(-5,-2,2,4,6),
    ((16,22,26),26):(-6,-5,-4,-2,1,2,3,4,5),
    ((16,22,30),22):(-6,-5,-2,2,4,6),
    ((16,22,34),22):(-7,-5,-2,2,3,4,6),
}


def additions(used):
    out=[]
    for p in TRIPLES:
        mask=used.copy()
        for i in p:
            delta=OVERRIDES.get((p,i),OFFSETS[i])
            mask[i,7+np.array(delta)]=1
        out.append(mask)
    return np.stack(out)


def metrics(obs,training,masks):
    parts=gn.contributions(obs,training)
    data=np.einsum('mij,ijd->mid',masks,parts)
    return soft_bits(data.reshape(-1,4)).reshape(len(masks),40,2)


def classify(target,before,after):
    if before==target:
        return 'kept' if after==target else 'loss'
    if after==target:
        return 'gain'
    return 'same wrong' if before==after else 'changed wrong'


def transfer(target,options,frames,used):
    # An existing legal path that strictly beats truth proves a miss.
    # Decode every remaining case, even an apparent numerical tie.
    t=h.labels(target)
    masks=additions(used)
    union={w for _,x,y in options for w in (x,y)}
    assert len(union)==47 and target not in union
    rivals=sorted(union)
    diff=np.stack([signs(t)-signs(h.labels(w)) for w in rivals]).reshape(len(union),80)
    for z in frames:
        assert all(decode(target,z,m)==target for m in masks)
    counts=np.zeros((2,len(TRIPLES)),int)
    peak=np.full((2,len(TRIPLES)),-np.inf)
    exact=[set(),set()]
    for j,row in enumerate(options):
        train=h.labels(row[0])
        for k,z in enumerate(frames):
            soft=metrics(z,train,masks)
            if j%384==0:
                assert decode(row[0],z,used)==row[k+1]
                for m,actual in zip(masks,soft):
                    np.testing.assert_allclose(actual,soft_bits(matched(z,m,train)),
                                               rtol=0,atol=1e-9)
            gaps=soft.reshape(len(masks),80)@diff.T
            if not np.isfinite(gaps).all():
                raise ValueError('nonfinite margin')
            low=gaps.min(axis=1)
            peak[k]=np.maximum(peak[k],low)
            for i in np.flatnonzero(low>=-1e-8):
                counts[k,i]+=1
                w,gap=solve(soft[i],t,())
                assert w==decode(row[0],z,masks[i])
                if w==target:
                    assert solve(soft[i]-1e-5*signs(t),t,())[0]==target
                    exact[k].add((j,int(i)))
                else:
                    assert gap< -1e-8
    for k,name in enumerate(gn.FRAMES):
        print(name,'remaining',counts[k].tolist(),'peak',peak[k].round(4).tolist(),
              'exact',len(exact[k]),'per mask',sorted(Counter(i for j,i in exact[k]).items()))
    print('both',len(exact[0]&exact[1]))
    return exact


def controls(target,options,frames,used):
    masks=additions(used)
    counts=[Counter(),Counter()]
    for row in options[::384]:
        for k,z in enumerate(frames):
            before=row[k+1]
            assert decode(row[0],z,used)==before
            for mask in masks:
                counts[k][classify(target,before,decode(row[0],z,mask))]+=1
    assert all(sum(c.values())==36 for c in counts)
    return counts


def evaluate(seed,record):
    target,options,_,corr,used,raw=record
    h.fr.summarize(target,options)
    if seed==4801966:
        return transfer(target,options,[corr,raw],used)
    result=controls(target,options,[corr,raw],used)
    print(seed,*[dict(c) for c in result],flush=True)
    return result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
