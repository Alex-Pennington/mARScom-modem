# SPDX-License-Identifier: GPL-3.0-or-later
"""Feasibility cuts for a shared subset of twenty additions on fixed rows."""
from sites604gu import SITES,aq,gp,h,np,PANEL,Path,TemporaryDirectory,report,gt,cohort
from third604gl import check
from force604gk import solve,signs,matched,soft_bits

OFFSETS=[gp.OFFSETS[i] for i in SITES]
DIMS=tuple(1<<len(offsets) for offsets in OFFSETS)


def choices(used):
    selections=[]
    for i,offsets,n in zip(SITES,OFFSETS,DIMS):
        rows=np.tile(used[i],(n,1))
        for bit,offset in enumerate(offsets):
            rows[((np.arange(n)>>bit)&1)==1,7+offset]=1
        selections.append(rows)
    np.testing.assert_array_equal([row[-1] for row in selections],
                                  gp.additions(used)[3,list(SITES)])
    return selections


def setup(r,j):
    target,options,_,corr,used,raw=r
    t=h.labels(options[j][0])
    selections=choices(used)
    terms=[]
    for z in [corr,raw]:
        pieces=gp.gn.contributions(z,t)
        base=soft_bits(matched(z,used,t))
        levels=[soft_bits(rows@pieces[i]) for i,rows in zip(SITES,selections)]
        np.testing.assert_allclose([a[0] for a in levels],base[list(SITES)],atol=1e-9,rtol=0)
        terms.append((base,levels))
    return terms


def adjusted(terms,row):
    base,levels=terms
    result=base.copy()
    result[list(SITES)]=[v[j] for v,j in zip(levels,row)]
    return result


def margins(target,other,terms,rows):
    base,levels=terms
    diff=signs(h.labels(target))-signs(h.labels(other))
    values=np.full(len(rows),float((base*diff).sum()))
    for k,i in enumerate(SITES):
        gains=(levels[k]-base[i])@diff[i]
        values+=gains[rows[:,k]]
    return values


def search(records,cases,rows,exe):
    cache={}
    cuts=[]
    while len(rows):
        index=len(rows)//2
        row=rows[index]
        batch=[]
        for seed,j in cases:
            r=records[seed][0]
            target=r[0]
            labels=h.labels(target)
            if (seed,j) not in cache:
                cache[seed,j]=setup(r,j)
            for frame,terms in enumerate(cache[seed,j]):
                soft=adjusted(terms,row)
                batch.append(soft)
                w,gap=solve(soft,labels,())
                if w==target:
                    if solve(soft-1e-5*signs(labels),labels,())[0]!=target:
                        raise ValueError('tie or near-tie')
                    continue
                direct=check(target,soft)-check(w,soft)
                if direct>=-1e-8 or abs(direct-gap)>1e-8:
                    raise ValueError('unverified rival')
                values=margins(target,w,terms,rows)
                assert np.isfinite(values).all() and abs(values[index]-direct)<1e-8
                old=len(rows)
                rows=rows[values>=-1e-8]
                cuts.append((seed,j,frame,old-len(rows)))
                assert len(rows)<old
                break
            else:
                continue
            break
        else:
            expected=[records[s][0][0] for s,j in cases for _ in range(2)]
            np.testing.assert_array_equal(aq.closed(exe,np.stack(batch)),expected)
            print('verified example',row.tolist(),'upper count',len(rows),flush=True)
            return rows,cuts,tuple(map(int,row))
    return rows,cuts,None


def evaluate(records,exe):
    rows=np.indices(DIMS,dtype=np.int16).reshape(3,-1).T
    assert len(rows)==2**20
    lost,gains=cohort(records[4801458][0][0],records[4801458][1])
    assert lost.tolist()==[877] and len(gains)==1
    j=int(gains[0])
    print('gain index',j)
    cases=[(4801458,877),(4801458,j)]
    for stage in (1,2,3):
        if stage==2:
            cases.extend([(4900523,848),(4900523,1145)])
        if stage==3:
            r,a=records[4900523]
            split=np.flatnonzero((a[:,:,0]==r[0]).all(axis=0)&(a[0,:,1]!=a[1,:,1]))
            assert len(split)==26
            cases.extend((4900523,int(index)) for index in split)
        rows,cuts,example=search(records,cases,rows,exe)
        print('stage',stage,'cut count',len(cuts),'removed',sum(x[-1] for x in cuts),
              'cuts',cuts[:12],flush=True)
        if example is None:
            print('infeasible',stage)
            break
    return rows,example


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        exe=Path(tmp)/'closed'
        aq.build(exe)
        records={}
        def collect(seed,r):
            if seed in (4801458,4900523):
                records[seed]=(r,gt.evaluate(seed,r,exe))
        report(collect)
        evaluate(records,exe)
