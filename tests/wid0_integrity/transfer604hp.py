# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen phase weighting on four held-out and eight earlier inputs."""
from pathlib import Path
from phase604ho import features,frozen,h,np,distance
from spectral604hd import paired,decision,fy,FRESH as HD
from disjoint604gt import PANEL as GT

FRESH=[(1,[4801960,-5,75,20,0.5,6,300,2350,'dual']),
       (1,[4807318,-5,75,20,1,0,300,2350,'dual']),
       (2,[4909890,-5,75,20,0.5,0,450,2550,'dual']),
       (2,[4900499,-5,-75,-20,0.5,6,300,2700,'dual'])]


def scores(c,z,used):
    data={w:features(w,z,used) for w in c}
    return {w:a[0] for w,a in data.items()},{w:a[3:]@frozen() for w,a in data.items()}


def transitions(t,old,new):
    return (old!=t and new==t,old==t and new!=t,
            new is not None and new!=t and new!=old)


def evaluate(seed,r):
    t,opts,c,corr,used,raw=r
    assert c==fy.u.pools(opts)['shared']
    result=[]
    for name,views in zip(['gain','phase'],zip(scores(c,corr,used),scores(c,raw,used))):
        winner=paired(views)
        if len(c)==1:
            assert winner==next(iter(c))
        errors=[None if w is None else distance(w,t) for w in map(decision,views)]
        outcome='abstain' if winner is None else ('correct' if winner==t else 'wrong')
        print(seed,name,'shared',len(c),'reference votes',c[t],'errors',errors,
              'joint',outcome,flush=True)
        result.append(winner)
    if seed==4903911:
        from spectral604hd import score
        prior=paired([score(c,z,used)[1] for z in (corr,raw)])
        def first(w):
            return next(i for i,(_,x,y) in enumerate(opts) if w==x==y)
        assert result[1]!=prior and (first(result[1]),first(prior))==(130,9)
        assert distance(t,result[1])==distance(t,prior)==22
    return transitions(t,*result)


def summarize(data):
    if len(data)!=4:
        raise ValueError('one four-input panel expected')
    print('gains losses new wrongs',np.array(data,dtype=int).sum(axis=0).tolist())


def replay(panel,archive,callback):
    f=fy.f
    patch=f.a.patch.object
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',fy.dual),patch(f,'WRONG',{a[0] for _,a in panel[::2]}):
        f.run(archive,panel,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    args=fy.f.a.sys.argv[1:]
    archive={}
    if args==['--earlier']:
        panels=[GT,HD]
    else:
        panels=[FRESH]
        if args:
            root,seen=map(Path,args)
            excluded=set(map(int,seen.read_text().split()))
            archive,panel=fy.f.choose(root,excluded,'604hp',1)
            assert panel==FRESH and excluded.isdisjoint(a[0] for _,a in FRESH)
    for panel in panels:
        data=[]
        replay(panel,archive,lambda s,r:data.append(evaluate(s,r)))
        summarize(data)
