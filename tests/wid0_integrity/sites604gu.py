# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate the three direct losses and replay the corresponding gain controls."""
from disjoint604gt import aq,gp,h,np,PANEL,Path,TemporaryDirectory,report
import disjoint604gt as gt

SITES=(16,19,22)
GROUPS=[tuple(v for k,v in enumerate(SITES) if i>>k&1) for i in range(8)]


def masks(used):
    full=aq.variants(used)[4]
    assert gp.TRIPLES[3]==SITES
    out=np.stack([used]*len(GROUPS))
    for row,g in zip(out,GROUPS):
        row[list(g)]=full[list(g)]
    np.testing.assert_array_equal(out[-1],full)
    return out


def minimal(flags):
    return [g for g,val in zip(GROUPS,flags) if val and
            not any(other and set(t)<set(g) for t,other in zip(GROUPS,flags))]


def cohort(target,a):
    before,after=a[:,:,0],a[:,:,1]
    orig=(before==target).all(axis=0)
    exact=(after==target).all(axis=0)
    direct=orig&~exact&(after[0]==after[1])
    return np.flatnonzero(direct),np.flatnonzero(~orig&exact)


def assess(seed,r,original,exe):
    target,options,_,corr,used,raw=r
    losses,gains=cohort(target,original)
    expected={4801458:([877],1),4900523:([848,1145],226)}
    assert (losses.tolist(),len(gains))==expected[seed]
    indices=np.r_[losses,gains]
    panel=masks(used)
    train=[h.labels(options[j][0]) for j in indices]
    a=np.stack([aq.closed(exe,np.stack([gp.metrics(z,t,panel) for t in train]))
                for z in [corr,raw]])
    np.testing.assert_array_equal(a[:,:,[0,7]],original[:,indices,:2])
    return a


def summarize(seed,target,a):
    n=1 if seed==4801458 else 2
    exact=(a==target).all(axis=0)
    wrong=(a[0]==a[1])&~exact
    print(seed,'losses retained',exact[:n].sum(axis=0).tolist(),
          'gains kept',exact[n:].sum(axis=0).tolist())
    print('distinct final rivals',len(set(a[0,:n,-1])))
    for i in range(n):
        final=a[0,i,-1]
        assert wrong[i,-1] and exact[i,0]
        same=(a[:,i,:]==final).all(axis=0)
        print('loss',i,'first damage',minimal(~exact[i]),'shared wrong',minimal(wrong[i]),
              'same final rival',minimal(same),'errors',(int(final,16)^int(target,16)).bit_count())
        print('pairs',[('exact' if truth else 'final' if end else 'other' if err else 'split')
                       for truth,end,err in zip(exact[i],same,wrong[i])])
    return {g for g,e,c in zip(GROUPS,exact[:n].all(axis=0),exact[n:].any(axis=0)) if g and e and c}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as d:
        exe=Path(d)/'closed'
        aq.build(exe)
        sets=[]
        def callback(seed,r):
            orig=gt.evaluate(seed,r,exe)
            sets.append(summarize(seed,r[0],assess(seed,r,orig,exe)))
        # Only the two inputs with transitions, preserving the original
        # four-case selection and archive check in the driver.
        def filter_input(seed,r):
            if seed in (4801458,4900523):
                callback(seed,r)
        report(filter_input)
        assert len(sets)==2
        print('jointly eligible',sorted(set.intersection(*sets)))
