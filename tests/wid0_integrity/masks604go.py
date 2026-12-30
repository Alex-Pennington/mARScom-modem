# SPDX-License-Identifier: GPL-3.0-or-later
"""Common additive masks at fixed gains, using the same choice for every rival."""
import attain604gn as gn
from attain604gn import h,signs,np,matched,soft_bits,check,report
from force604gk import solve,decode


def frontier(values):
    """Indices of unique undominated rows, first occurrence for identical rows."""
    if values.ndim!=2 or not values.shape[1] or not np.isfinite(values).all():
        raise ValueError('need finite coordinates')
    remaining=np.lexsort(-values[:,::-1].T)
    selected=[]
    while len(remaining):
        i=remaining[0]
        selected.append(i)
        remaining=remaining[np.any(values[remaining]>values[i],axis=1)]
    return np.array(selected,dtype=int)


def candidates(t,frames,used,triples):
    parts=[gn.contributions(z,t) for z in frames]
    sites={}
    for i in sorted(set().union(*triples)):
        masks=gn.subsets(used[i])
        vals=np.hstack([soft_bits(masks@part[i])*signs(t[i]) for part in parts])
        keep=frontier(vals)
        sites[i]=(masks[keep],vals[keep])
        print('site',i,'masks',len(masks),'frontier',len(keep),flush=True)
    return sites


def margins(t,base,sites,triple,rivals):
    """One column per frame and rival, evaluated at the same three masks."""
    stock=[]
    gains=[[] for _ in triple]
    for frame,(soft,words) in enumerate(zip(base,rivals)):
        if not words:
            continue
        diff=signs(t)-signs(np.stack([h.labels(w) for w in words]))
        stock.append((soft*diff).sum(axis=(1,2)))
        for pos,i in enumerate(triple):
            updated=sites[i][1][:,2*frame:2*frame+2]*signs(t[i])
            gains[pos].append((updated-soft[i])@diff[:,i].T)
    return np.concatenate(stock),[np.hstack(g) for g in gains]


def screen(stock,gains,rows=None,block=2048):
    """Return all choices still possible, including numerical ties."""
    dims=tuple(map(len,gains))
    total=int(np.prod(dims)) if rows is None else len(rows)
    retained=[]
    bounds=[]
    for start in range(0,total,block):
        stop=min(total,start+block)
        idx=(np.stack(np.unravel_index(np.arange(start,stop),dims),axis=1)
             if rows is None else rows[start:stop])
        delta=stock+gains[0][idx[:,0]]
        for j,g in enumerate(gains[1:],1):
            delta+=g[idx[:,j]]
        if not np.isfinite(delta).all():
            raise ValueError('invalid margins')
        low=delta.min(axis=1)
        keep=low>=-1e-8
        retained.append(idx[keep])
        bounds.append(low[keep])
    return np.vstack(retained),np.concatenate(bounds)


def certify(target,frames,used,sites,triple,base,rivals):
    t=h.labels(target)
    rows,low=screen(*margins(t,base,sites,triple,rivals))
    count=len(rows)
    attempts=0
    while len(rows):
        # Choose a feasible example or get new exclusion witnesses.
        chosen=rows[int(low.argmax())]
        mask=used.copy()
        for i,j in zip(triple,chosen):
            mask[i]=sites[i][0][j]
        assert (mask>=used).all()
        new=[[] for z in frames]
        for k,z in enumerate(frames):
            soft=soft_bits(matched(z,mask,t))
            expected=base[k].copy()
            for i,j in zip(triple,chosen):
                expected[i]=sites[i][1][j,2*k:2*k+2]*signs(t[i])
            np.testing.assert_allclose(soft,expected,atol=1e-9,rtol=0)
            w,gap=solve(soft,t,())
            assert w==decode(target,z,mask)
            if w!=target:
                direct=check(target,soft)-check(w,soft)
                if abs(direct-gap)>1e-8 or direct>=-1e-8:
                    raise ValueError('uncertified rival')
                new[k].append(w)
            elif solve(soft-1e-5*signs(t),t,())[0]!=target:
                raise ValueError('unresolved tie or near-tie')
        attempts+=1
        if not any(new):
            return count,attempts,mask
        remain,low=screen(*margins(t,base,sites,triple,new),rows=rows)
        assert len(remain)<len(rows) and not (remain==chosen).all(axis=1).any()
        rows=remain
    return count,attempts,None


def evaluate(seed,record,lookup=None,triples=None):
    if seed!=4801966:
        return
    target,_,_,corr,used,raw=record
    frames=[corr,raw]
    t=h.labels(target)
    base=[soft_bits(matched(z,used,t)) for z in frames]
    if lookup is None:
        lookup=[gn.witnesses(target,soft) for soft in base]
    if triples is None:
        triples=gn.evaluate(seed,record,lookup)
    rivals=[entry[1] for entry in lookup]
    sites=candidates(t,frames,used,triples)
    result={}
    for triple in sorted(triples):
        total=int(np.prod([len(sites[i][0]) for i in triple]))
        left,n,mask=certify(target,frames,used,sites,triple,base,rivals)
        if mask is not None:
            result[triple]=mask
        print(triple,'total',total,'initial survivors',left,'probes',n,
              'strict success',mask is not None,flush=True)
    print('feasible triples',len(result),sorted(result))
    return result


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(evaluate)
