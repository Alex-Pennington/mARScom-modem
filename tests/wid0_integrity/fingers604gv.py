# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate the added fingers at symbol 16 with fixed 19/22 edits."""
from sites604gu import aq,gp,h,np,PANEL,Path,TemporaryDirectory,report,gt,cohort,masks

OFFSETS=gp.OFFSETS[16]


def grid(used):
    if len(OFFSETS)!=7 or len(set(OFFSETS))!=7:
        raise ValueError('expected seven distinct offsets')
    out=masks(used)[[0,2,4,6]].repeat(128,axis=0)
    for j,offset in enumerate(OFFSETS):
        out[((np.arange(len(out))>>j)&1)==1,16,offset+7]=1
    np.testing.assert_array_equal(out[[0,127,128,255,256,383,384,511]],masks(used))
    return out


def outcomes(r,a,indices,ids,exe):
    target,options,_,corr,used,raw=r
    chosen=grid(used)[ids]
    rows=[]
    for j in indices:
        train=h.labels(options[j][0])
        data=np.stack([gp.metrics(z,train,chosen) for z in [corr,raw]])
        words=aq.closed(exe,data)
        for full,arm in [(0,0),(511,1)]:
            if full in ids:
                np.testing.assert_array_equal(words[:,ids.index(full)],a[:,j,arm])
        rows.append((words==target).all(axis=0))
    return np.array(rows)


def screen(records,exe):
    constraints=[]
    ids=list(range(512))
    for seed,(r,a) in sorted(records.items()):
        direct,gains=cohort(r[0],a)
        focus=np.r_[direct,gains] if seed==4801458 else direct
        assert len(focus)==2
        rows=outcomes(r,a,focus,ids,exe)
        constraints.extend(rows)
        print(seed,'distinct masks',len(np.unique(grid(r[4]),axis=0)))
        print('each',rows.sum(axis=1).tolist(),'together',int(rows.all(axis=0).sum()))
    rows=np.stack(constraints)
    for b in range(4):
        group=rows[:,128*b:128*(b+1)]
        print('19/22',b,'individual',group.sum(axis=1).tolist(),
              'first pair',int(group[:2].all(axis=0).sum()),
              'all',int(group.all(axis=0).sum()))
    keep=np.flatnonzero(rows.all(axis=0)).tolist()
    print('first screen',len(keep),keep[:10],flush=True)
    if not keep:
        return []
    r,a=records[4900523]
    old,new=a[:,:,0],a[:,:,1]
    split=np.flatnonzero((old==r[0]).all(axis=0)&(new[0]!=new[1]))
    assert len(split)==26
    for k,j in enumerate(split,1):
        result=outcomes(r,a,[j],keep,exe)[0]
        keep=[i for i,ok in zip(keep,result) if ok]
        print('split',k,'survive',len(keep),flush=True)
        if not keep:
            return []
    gains=cohort(r[0],a)[1]
    assert len(gains)==226
    retained=outcomes(r,a,gains,keep,exe).sum(axis=0)
    print('retained gains',list(zip(keep,retained.tolist())))
    return [i for i,n in zip(keep,retained) if n]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        exe=Path(d)/'closed'
        aq.build(exe)
        records={}
        def collect(seed,r):
            if seed in (4801458,4900523):
                records[seed]=(r,gt.evaluate(seed,r,exe))
        report(collect)
        print('eligible',screen(records,exe))
