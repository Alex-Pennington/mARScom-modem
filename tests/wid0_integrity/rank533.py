# SPDX-License-Identifier: GPL-3.0-or-later
"""Rank the whole projected union by two quadratic gains per word.
Compare each selected fit against direct least squares before scoring truth."""
from time import process_time
from audit525 import matrix,digits
from template533 import np,map529,lag531,ROOT,word,unpack,project,shape,patch,read,evaluate,BANDS,metrics,smooth
from replay533 import block


def quadratic(z,words):
    n=z.y.shape[1]
    v=np.polynomial.legendre.legvander((np.arange(n)+z.start+.5)/1280-1,2)
    encoded=digits((words[:,None]>>np.arange(40))&1)
    cuts=[]
    for bank in z.bank:
        active=np.flatnonzero((bank!=0).any((0,1)))
        cuts.append(slice(active[0],active[-1]+1))
    energy=(abs(z.y)**2).sum(1)
    scores=[]
    for start in range(0,len(words),64):
        group=encoded[start:start+64]
        x=np.zeros((len(group),2,n),complex)
        for k,sl in enumerate(cuts):
            x[:,:,sl]+=z.bank[k,group[:,k],:,sl]
        design=(x[:,:,:,None]*v).transpose(0,1,3,2).reshape(len(group),6,n)
        rhs=design.conj()@z.y.T
        coeff=np.linalg.solve(design.conj()@design.transpose(0,2,1),rhs)
        scores.append((rhs.conj()*coeff).sum(1).real/energy)
    scores=np.vstack(scores)
    for k in set(scores.argmax(0)):
        a=(matrix(z,words[k])[:,:,None]*v[:,None,:]).reshape(n,6)
        fitted=a@np.linalg.lstsq(a,z.y.T,rcond=None)[0]
        np.testing.assert_allclose(scores[k],(abs(fitted)**2).sum(0)/energy,atol=1e-11,rtol=0)
    return scores


def inspect():
    seed,i=5330301,3
    rec=read(seed)
    fit=evaluate(rec)['blind']
    assert fit['accepted']==10 and len(set(r[1] for r in fit['choices']))==1
    with patch.object(map529,'root',lag531.dest):
        z=map529.grid(seed,'lag10',i)
    filtered=shape(z,BANDS[fit['choices'][0][1]],rec.frequency,z.lag)
    pools=[project(grid,j) for grid in (z,filtered) for j in range(3)]
    words=np.unique(np.concatenate([r[0] for r in pools]))
    leaders=set(block(seed,i)[1])|{w for _,a,b in pools for w in (a,b)}
    for grid,name in [(z,'nominal'),(filtered,'filtered')]:
        start=process_time()
        scores=quadratic(grid,words)
        elapsed=process_time()-start
        winners=words[scores.argmax(0)]
        shortlist=leaders|set(winners)
        values={w:np.r_[metrics(grid,w)[3:]+1,smooth(grid,w)] for w in shortlist}
        ref=unpack((ROOT/str(seed)/'reference').read_text())
        truth=word(ref[40*i:40*(i+1)])
        ix=np.flatnonzero(words==truth).item()
        oracle=np.r_[metrics(grid,truth)[3:]+1,smooth(grid,truth)]
        rival=np.stack([v for w,v in values.items() if w!=truth]).max(0)
        print(name,len(words),'CPU seconds',round(elapsed,3),
              'rank',1+(scores>scores[ix]+1e-10).sum(0),
              'winner errors',[int(w^truth).bit_count() for w in winners],
              'oracle predictive margins',np.round(1000*(oracle-rival),3),flush=True)


if __name__=='__main__':
    inspect()
