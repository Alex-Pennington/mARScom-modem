# SPDX-License-Identifier: GPL-3.0-or-later
"""Transfer one frozen finger pattern to four disjoint stored-export inputs."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import frames604fy as fy
import agreement604gq as aq
from agreement604gq import gp,np,h

PANEL=[(1,[4801458,-5,75,20,0.5,-6,300,2700,'dual']),
       (1,[4801793,-5,-75,-20,0.5,0,300,2350,'dual']),
       (2,[4900523,-5,-75,-20,2,-6,300,2700,'dual']),
       (2,[4904566,-5,75,20,1,6,300,2700,'dual'])]


def proposal_counts(target,a,b):
    out=Counter()
    for (n,f),(x,y) in zip(a.T,b.T,strict=True):
        orig=n==f==target
        edit=x==y==target
        wrong=n==f!=target
        new=x==y!=target
        out['kept']+=int(orig and edit)
        out['gain']+=int(edit and not orig)
        out['loss']+=int(orig and not edit)
        out['new wrong']+=int(new and (not wrong or n!=x))
        out['gone wrong']+=int(wrong and (not new or n!=x))
        out['changed wrong']+=int(wrong and new and n!=x)
        out['same wrong']+=int(wrong and new and n==x)
        out['lost to wrong']+=int(orig and new)
    return out


def evaluate(seed,record,exe):
    target,options,_,corr,used,raw=record
    h.fr.summarize(target,options)
    assert gp.TRIPLES[3]==(16,19,22)
    masks=aq.variants(used)[[0,4,13]]
    train=[h.labels(w) for w,x,y in options]
    outputs=[]
    for k,z in enumerate([corr,raw]):
        data=np.stack([gp.metrics(z,t,masks) for t in train])
        view=aq.closed(exe,data)
        np.testing.assert_array_equal(view[:,0],[row[k+1] for row in options])
        outputs.append(view)
    return np.stack(outputs)


def analysis(seed,record,words):
    target=record[0]
    assert words.shape==(2,1536,3)
    original,selected,shifted=words.transpose(2,0,1)
    print(seed,flush=True)
    for name,a in zip(('original','selected','shifted'),[original,selected,shifted]):
        c=aq.shared(a)
        print(name,'per frame',(a==target).sum(axis=1).tolist(),'joint',c[target],
              'shared wrong',sum(c.values())-c[target],'distinct wrong',len(set(c)-{target}))
    for name,a,b in [('selected',original,selected),('shifted',original,shifted),
                     ('shift to selected',shifted,selected)]:
        counts=proposal_counts(target,a,b)
        assert counts['kept']+counts['gain']==aq.shared(b)[target]
        assert counts['kept']+counts['loss']==aq.shared(a)[target]
        assert counts['new wrong']+counts['same wrong']==sum(aq.shared(b).values())-aq.shared(b)[target]
        assert counts['gone wrong']+counts['same wrong']==sum(aq.shared(a).values())-aq.shared(a)[target]
        base_exact=(a==target).all(axis=0)
        edit_exact=(b==target).all(axis=0)
        wrong=(b[0]==b[1])&~edit_exact
        new=wrong & (a!=b).any(axis=0)
        assert counts['gain']==(edit_exact&~base_exact).sum()
        assert counts['loss']==(base_exact&~edit_exact).sum()
        assert counts['new wrong']==new.sum()
        print(name,dict(counts),'exact to wrong indices',np.flatnonzero(base_exact&wrong).tolist(),
              'novel wrong identities',len(set(b[0,wrong])-set(aq.shared(a))),flush=True)


def report(callback):
    f=fy.f
    archive={}
    if len(f.a.sys.argv)>1:
        root,seen=map(Path,f.a.sys.argv[1:])
        excluded=set(map(int,seen.read_text().split()))
        archive,panel=f.choose(root,excluded,'604gt',1)
        assert panel==PANEL and excluded.isdisjoint({v[0] for _,v in PANEL})
    wrong={v[0] for _,v in PANEL[::2]}
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',fy.dual),patch(f,'WRONG',wrong):
        f.run(archive,PANEL,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as work:
        exe=Path(work)/'closed'
        aq.build(exe)
        report(lambda s,r:analysis(s,r,evaluate(s,r,exe)))
