# SPDX-License-Identifier: GPL-3.0-or-later
"""Apply a single frozen two-estimator vote to six archived controls.
These are diagnostics, never fresh statistical evidence. Read labels last."""
from adjacent533 import (read,block,map529,evaluate,BANDS,shape,project,np,quadratic,external,
                         patch,flank533,score,ROOT,json,replay,outcome,word,unpack)


def vote(s,i):
    meta,(a,b,c)=block(s,i)
    d=int(meta[1])
    assert d and a!=b==c and .25<=meta[5]<.40
    rec=read(s)
    dual=evaluate(rec)['blind']
    bands={r[1] for r in dual['choices']}
    if len(bands)!=1 or 0 in bands:
        return None,'unstable filter'
    band=BANDS[bands.pop()]
    grid=map529.grid(s,'stock',i)
    assert grid.lag==rec.delay==d
    z=shape(grid,band,rec.frequency,d)
    pool=[project(x,j)[0] for x in (shape(grid,None,0,d),z) for j in range(3)]
    words=np.unique(np.concatenate(pool+[np.array([a,b])]))
    values=[quadratic(z,words)]
    for index in [0,1]:
        def selected(seed,k):
            meta,passes=block(seed,k)
            return meta,(passes[index],)*3
        with patch.object(flank533,'block',selected):
            coef=external(s,i,d,ROOT,'stock',band,rec.frequency)
        values.append(score(z,words,coef))
    v=np.hstack(values)
    picks=words[v.argmax(0)]
    if len(set(picks))!=1 or v.max(0).min()<=0 or np.diff(np.sort(v,axis=0)[-2:],axis=0).min()<=1e-10:
        return None,'vote veto'
    return int(picks[0]),'confirms' if picks[0]==c else 'replace'


def diagnostic(s,i):
    p=ROOT/str(s)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    assert all(stock[:3]) and stock[3]==4*len(stock[-1]) and not stock[6] and 0<i<stock[3]//40-1
    pick,why=vote(s,i)
    out=replay(s,stock,{i:pick}) if why=='replace' else stock
    ref=(p/'reference').read_text()
    print(s,i,why,outcome(stock,ref,t[8]),outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    for pair in [(5300101,1),(5301201,4),(5302204,9),(5302206,5),(5310203,1),(5310206,2)]:
        diagnostic(*pair)
