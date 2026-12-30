# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate gain estimation from score contributions on stored observations."""
from missing604fz import fy,f,u,rivals
from frames604fy import h,np


def outside(group):
    if group not in range(4):
        raise ValueError('expected a contiguous quarter')
    return np.arange(40)//10!=group


def without(weights,keep):
    remaining=weights*keep[None,:]
    den=remaining.sum(axis=1,keepdims=True)
    if not np.all(den>0):
        raise ValueError('no gain donors')
    return remaining/den


def contributions(z,weights,used,rows=slice(None)):
    g=weights@z
    return ((2*(z[:,rows]*g.conj()).real-abs(g)**2)*used[rows]).sum(axis=-1)


def metrics(values):
    # The last entry is always truth. Rival identities stay in the same order.
    gaps=values[-1]-values[:-1]
    if not np.isfinite(gaps).all():
        raise ValueError('invalid score')
    return gaps


def analyze(seed,record):
    target,options,shared,corr,used,raw=record
    words=sorted(rivals(target,options)['union'])
    if not words:
        print(seed,'no rivals')
        return
    labels=np.array([h.labels(x) for x in words+[target]])
    weights=h.weights()
    for name,obs in [('native',corr),('flat',raw)]:
        z=obs[np.arange(40),:,labels]
        assert z.shape==(len(words)+1,40,15)
        base=contributions(z,weights,used)
        full=metrics(base.sum(axis=1))
        direct=np.array([h.score(x,obs,used).sum() for x in words+[target]])
        np.testing.assert_allclose(full,metrics(direct),rtol=0,atol=1e-8)
        leader=int(full.argmin())
        if seed==4801966:
            assert len(words)==47 and f.fr.t.distance(target,words[leader])==17
        for group in range(4):
            keep=outside(group)
            both=contributions(z,without(weights[keep],keep),used,keep)
            arms=[('score',base[:,keep]),('both',both)]
            empty=np.flatnonzero(weights[:,keep].sum(axis=1)==0)
            if empty.size:
                assert group in (0,3) and np.all(~keep[empty])
                print(seed,name,group,'fit unsupported',empty.tolist())
            else:
                refit=contributions(z,without(weights,keep),used)
                np.testing.assert_allclose(both,refit[:,keep],atol=1e-8,rtol=0)
                arms.append(('fit',refit))
            for arm,values in arms:
                gaps=metrics(values.sum(axis=1))
                losses=int(((full>0)&(gaps<=0)).sum())
                gains=int(((full<=0)&(gaps>0)).sum())
                if seed==4801966 and group==1 and arm=='score':
                    assert abs(gaps[leader]-{'native':225.062,'flat':211.818}[name])<0.001
                print(seed,name,group,arm,len(words),int((full<=0).sum()),
                      int((gaps<=0).sum()),losses,gains,f'{gaps[leader]:.6f}',
                      f'{gaps.min():.6f}',f.fr.t.distance(target,words[gaps.argmin()]))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    fy.report(analyze)
