# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate the filter in Walsh generation and scoring at fixed sample indices.
Reconstruct the unfiltered bank and check it against the native trace first."""
from copy import copy
from functools import lru_cache
from pathlib import Path
from passband533 import ROOT, read, evaluate, BANDS, pulse, np, json
from replay533 import block, collect, replay, lag531, map529, patch, word, outcome
from trace529 import unpack
from project532 import project
from verify529 import metrics
from smooth532 import smooth


@lru_cache(None)
def chips():
    text=(Path('lag531')/'m110d/appd_walsh.h').read_text()
    state=list(map(int,text.split('kTriInit[159] = {')[1].split('}')[0].split(',')))
    assert len(state)==159
    seq=[]
    for _ in range(40*32):
        for j in range(16):
            state=[state[158]^state[31]]+state[:-1]
        seq.append(4*state[2]+2*state[1]+state[0])
    walsh=np.array([[0,0,0,0],[0,4,0,4],[0,0,4,4],[0,4,4,0]])
    symbols=np.array(seq).reshape(40,1,32)+np.tile(walsh,8)
    symbols[-1].reshape(4,4,8)[:,:,4:]+=4
    return np.exp(1j*np.pi/4*(symbols%8))


def shape(grid, band, frequency, lag):
    response,peak=pulse(band,frequency)
    z=copy(grid)
    z.lag=lag
    z.bank=np.zeros_like(grid.bank)
    for i,row in enumerate(chips()):
        for d,symbols in enumerate(row):
            tx=np.zeros(125,complex)
            tx[::4]=symbols
            v=np.convolve(tx,response)
            for path in [0,1]:
                k=2*(z.start+np.arange(z.y.shape[1]))-128*i-lag*path+peak
                mask=(k>=0)&(k<len(v))
                z.bank[i,d,path,mask]=v[k[mask]]
    return z


def predict(generation,scoring,base):
    rows=[project(generation,j) for j in range(3)]
    leaders={w for _,a,b in rows for w in (a,b)}
    words=sorted(set(base)|leaders)
    v=np.stack([np.r_[metrics(scoring,w)[3:]+1,smooth(scoring,w)] for w in words])
    winners=[words[k] for k in v.argmax(0)]
    margin=np.diff(np.sort(v,axis=0)[-2:],axis=0).min()
    accepted=(len(set(winners))==1 and winners[0] in leaders-set(base)
              and v.max(0).min()>0 and margin>1e-10)
    return winners,accepted,rows,margin


def audit(seed,i,lag,folder=None,name='stock',apply=False):
    rec=read(seed)
    fit=evaluate(rec)['blind']
    assert fit['accepted']==lag
    filters=set(r[1] for r in fit['choices'])
    if len(filters)!=1:
        print(seed,'inconsistent filters',fit['choices'])
        return
    band=BANDS[filters.pop()]
    p=ROOT/str(seed)
    t,_,_,_,[stock]=json.loads((p/'receiver').read_text())
    if folder==lag531.dest:
        collect(seed,lag,stock)
    with patch.object(map529,'root',folder or ROOT):
        z=map529.grid(seed,name,i)
    reference=shape(z,None,0,z.lag)
    np.testing.assert_allclose(reference.bank,z.bank,rtol=0,atol=1e-12)
    plain=shape(z,None,0,lag)
    matched=shape(z,band,rec.frequency,lag)
    base=block(seed,i)[1]
    for label,gen,score in [('NN',plain,plain),('NF',plain,matched),
                            ('FN',matched,plain),('FF',matched,matched)]:
        wins,ok,rows,margin=predict(gen,score,base)
        out=stock
        if apply and ok:
            assert z.lag==lag and (i+1)*40<=stock[3]
            out=replay(seed,stock,{i:wins[0]})
        ref=(p/'reference').read_text()
        truth=word(unpack(ref)[40*i:40*(i+1)])
        print(seed,i,lag,label,'present',[int(truth in w) for w,_,_ in rows],
              'leaders',[(int(a^truth).bit_count(),int(b^truth).bit_count()) for _,a,b in rows],
              'errors',[int(w^truth).bit_count() for w in wins],'pass',bool(ok),
              'min gap',round(1000*margin,3),'outcome',outcome(out,ref,t[8])[0],flush=True)


if __name__=='__main__':
    audit(5330301,3,10,lag531.dest,'lag10',True)
    audit(5330304,1,-10)
    audit(5330305,2,-19)
