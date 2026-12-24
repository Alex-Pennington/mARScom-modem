# SPDX-License-Identifier: GPL-3.0-or-later
"""Exposed counterfactuals only. Use the original stock sampling support.
Never change the neighbor, marker, stop or frozen rule."""
from flank533 import np,shape,external,score,read,evaluate,project,block,word,unpack,BANDS,map529,ROOT
from rank533 import quadratic
from unittest.mock import patch
import flank533
from replay533 import json,replay,outcome


def trace(s,i,lags):
    p=ROOT/str(s)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    rec=read(s)
    fit=evaluate(rec)['blind']
    bands=set(r[1] for r in fit['choices'])
    assert len(bands)==1
    band=BANDS[bands.pop()]
    grid=map529.grid(s,'stock',i)
    print(s,'native',rec.delay,'blind',fit['lags'],flush=True)
    for d in lags:
        matched=shape(grid,band,rec.frequency,d)
        plain=shape(grid,None,0,d)
        pool=[project(z,j)[0] for z in (plain,matched) for j in range(3)]
        words=np.unique(np.concatenate(pool+[np.array(block(s,i)[1])]))
        scores={'quadratic':quadratic(matched,words)}
        for j in ([0,1] if any(len(set(block(s,k)[1]))>1 for k in (i-1,i+1)) else [None]):
            def selected(seed,k):
                meta,passes=block(seed,k)
                return meta,passes if j is None else (passes[j],)*3
            with patch.object(flank533,'block',selected):
                coef=external(s,i,d,ROOT,'stock',band,rec.frequency)
            scores[f'side {j}']=score(matched,words,coef)
        for name,v in scores.items():
            picks=words[v.argmax(0)]
            out=stock
            if len(set(picks))==1 and v.max(0).min()>0 and picks[0]!=block(s,i)[1][2]:
                out=replay(s,stock,{i:int(picks[0])})
            ref=(p/'reference').read_text()
            truth=word(unpack(ref)[i*40:i*40+40])
            ix=np.flatnonzero(words==truth)
            print(s,i,d,name,len(words),'admitted',[int(truth in r) for r in pool],
                  'rank',1+(v>v[ix.item()]+1e-10).sum(0) if len(ix) else None,
                  'errors',[int(w^truth).bit_count() for w in picks],
                  'best',np.round(1000*v.max(0),3),
                  'outcome',outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    trace(5333204,6,[10])
    trace(5333202,3,[11,10,9])
    trace(5333202,2,[11,10,9])
