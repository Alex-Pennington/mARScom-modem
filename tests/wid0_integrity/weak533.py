# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc replay on measurable weak stops. Compare the filter leaders
against the union with nominal leaders and inspect downstream disagreement."""
from passband533 import ROOT,read,evaluate,BANDS,json,np
from template533 import shape,predict,block,map529,metrics,smooth,outcome
from suffix532 import inspect


def trial(seed):
    p=ROOT/str(seed)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    assert all(stock[:2]) and not stock[2]
    i=stock[4]
    rec=read(seed)
    fit=evaluate(rec)['blind']
    lag=fit['accepted']
    bands={r[1] for r in fit['choices']}
    if not lag or len(bands)!=1:
        print(seed,'preamble veto',flush=True)
        return
    assert rec.delay and all(len(set(block(seed,j)[1]))==1 for j in range(i))
    meta,base=block(seed,i)
    assert meta[5]<.25 and base[0]!=base[1]==base[2]
    z=map529.grid(seed,'stock',i)
    matched=shape(z,BANDS[bands.pop()],rec.frequency,lag)
    plain=shape(z,None,0,lag)
    wins,ok,rows,gap=predict(matched,matched,base)
    if not ok:
        print(seed,'no common winner',flush=True)
        return
    pick=wins[0]
    _,_,other,_=predict(plain,matched,base)
    pool=set(base)|{w for _,a,b in rows+other for w in (a,b)}
    def value(w):
        return np.r_[metrics(matched,w)[3:]+1,smooth(matched,w)]
    margins=value(pick)-np.stack([value(w) for w in pool-{pick}]).max(0)
    # Simulate the narrower vote even when the larger pool vetoes it.
    out,diffs=inspect(seed,{i:(base[2],pick,ok,3)})
    eligible=bool(min(margins)>1e-10 and not diffs and out[2] and
                  out[3]>=40*(i+1) and out[3]==4*len(out[-1]))
    ref=(p/'reference').read_text()
    print(seed,i,rec.delay,lag,'joint margins',np.round(margins*1000,3),
          'diffs',diffs,'end',out[3],outcome(out,ref,t[8]),'eligible',eligible,flush=True)


if __name__=='__main__':
    for s in [5330304,5330305,5310204,5320606]:
        trial(s)


def native_comparison():
    for seed,i in [(5330305,2),(5330304,1)]:
        z=map529.grid(seed,'stock',i)
        rec=read(seed)
        for band in [None,rec.edges]:
            model=shape(z,band,rec.frequency,z.lag)
            win,ok,rows,gap=predict(model,model,block(seed,i)[1])
            from trace529 import unpack
            from gate530 import word
            ref=word(unpack((ROOT/str(seed)/'reference').read_text())[i*40:i*40+40])
            print(seed,z.lag,band,ok,[int(w^ref).bit_count() for w in win],flush=True)
