# SPDX-License-Identifier: GPL-3.0-or-later
"""Score native and unrotated options in their respective correlation frames."""
from terms604fw import u,f,h,np,terms

KNOWN=f.FRESH[::2]
FRESH=[(1,[4808102,-5,75,20,0.5,-6,450,2550,'dual']),
       (1,[4801966,-5,75,20,1,-6,300,2350,'dual']),
       (1,[4808288,-5,75,20,1,0,450,2550,'dual']),
       (1,[4807806,-5,75,20,1,6,300,2700,'dual']),
       (2,[4904698,-5,75,20,0.5,-6,300,2700,'dual']),
       (2,[4904735,-5,-75,-20,2,-6,300,2700,'dual']),
       (2,[4909725,-5,-75,-20,0.5,-6,300,2350,'dual']),
       (2,[4909277,-5,-75,-20,2,0,300,2700,'dual'])]
WRONG={args[0] for _,args in KNOWN+FRESH[:2]+FRESH[4:6]}
original=f.extract


def validate(corr,raw,used,mask):
    np.testing.assert_array_equal(used,mask)
    energy=(abs(raw)**2).sum(axis=(1,2))
    assert np.all(energy>0)
    rot=(corr*raw.conj()).sum(axis=(1,2))/energy
    np.testing.assert_allclose(abs(rot),1,atol=1e-12,rtol=0)
    np.testing.assert_allclose(corr,raw*rot[:,None,None],atol=1e-10,rtol=1e-12)


def dual(seed,j,ref,row,trace):
    record=original(seed,j,ref,row,[s for s in trace if not s.startswith('Flat ')])
    raw,mask=h.observations([s.replace('Flat ','C603 ',1) for s in trace
                            if s.startswith(('Flat ','Self '))])
    validate(record[3],raw,record[4],mask)
    return (*record,raw)


def scores_for(pool,corr,used):
    parts={x:terms(x,corr,used).sum(axis=(1,2)) for x in pool}
    for s in (1.,0.5):
        yield s,{x:float(s*a-s*s*b) for x,(a,b) in parts.items()}


def evaluate(seed,record):
    target,options,shared,corr,used,raw=record
    sets=u.pools(options)
    assert shared==sets['shared'] and sum(sets['union'].values())==3072
    if seed in u.BASE:
        u.data(seed,record[:5])
    for name,obs in [('native',corr),('flat',raw)]:
        for s,scores in scores_for(sets['union'],obs,used):
            if s==1:
                assert max(abs(scores[x]-h.score(x,obs,used).sum()) for x in scores)<1e-8
            for key in [name,'union']:
                c=sets[key]
                front,ranks,dom=u.compare(target,c,scores)
                print('frame',seed,name,s,key,len(c),c[target],ranks,dom,len(front),
                      *f.outcome(target,c,front),flush=True)


def report(callback=evaluate):
    archive={}
    if len(f.a.sys.argv)>1:
        root,seen=map(f.a.Path,f.a.sys.argv[1:])
        archive,panel=f.choose(root,set(map(int,seen.read_text().split())),'604fy',2)
        assert panel==FRESH
    assert len({args[0] for _,args in KNOWN+FRESH})==10
    assert h.OBS.count('=corr[i]')==h.OBS.count('C603')==1
    raw=h.OBS.replace('C603','Flat').replace('=corr[i]','=raw604fr[i]')
    patch=f.a.patch.object
    with patch(h,'OBS',h.OBS+raw),patch(f,'extract',dual),patch(f,'WRONG',WRONG):
        f.run(archive,KNOWN+FRESH,callback)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report()
