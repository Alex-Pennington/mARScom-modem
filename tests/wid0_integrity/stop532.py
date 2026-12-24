# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate post-hoc audit of weak stops. Do not infer missing EOM or
change a preceding block. Receiver-only checks precede label comparison."""
from smooth532 import smooth,project,root,word,matrix,metrics,np
from map529 import grid
from gate530 import support,outcome,decode
from neighbor530 import folds
from trace529 import run,unpack,os,json
from unittest.mock import patch
import stop531,pending531


def inspect(seed):
    p=root/str(seed)
    t,order,noise,sha,[stock]=json.loads((p/'receiver').read_text())
    i=stock[4]
    assert all(stock[:2]) and not stock[2]
    assert (stop531.dest/f'{seed}.ok').read_text()==sha==(p/'ready').read_text()
    def trace(j):
        return [word(r) for r in np.fromfile(p/f'stock.{j}',count=127)[7:].astype(int).reshape(3,40)]
    prefix=all(len(set(trace(j)))==1 for j in range(i))
    z=grid(seed,'stock',i)
    assert z.lag
    first,before,last=trace(i)
    assert first!=before==last
    pre=min(support(seed)[1])>0 and min(folds(seed))>0
    wide=np.fromfile(stop531.dest/f'{seed}.wide.{i}').reshape(-1,2)
    assert int(wide[0,0])==before
    pool={first,before,*map(int,wide[1:10,0])}
    entries=[project(z,j) for j in range(3)]
    new=set(w for _,s,u in entries for w in (s,u))
    words=sorted(pool|new)
    scores=np.stack([np.r_[metrics(z,w)[3:]+1,smooth(z,w)] for w in words])
    winners=[words[k] for k in scores.argmax(0)]
    pick=winners[0]
    margin=np.diff(np.sort(scores,axis=0)[-2:],axis=0).min()
    accept=(pre and prefix and len(set(winners))==1 and pick in new and
            scores.max(0).min()>0 and margin>1e-10)
    out=stock
    if accept:
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        FIRST531=str(first),BEFORE531=str(before),STOP531=str(i),PICK531=str(pick)):
            digest,(_,_,[out]),logs=run(t,order,p/'audio',True,pending531.dest/'probe')
        assert digest==sha and out[:2]==stock[:2] and logs.count('pending531')==1
        bits=unpack(out[-1])
        np.testing.assert_array_equal(bits[:40*i],unpack(stock[-1]))
        if out[4]>i:
            np.testing.assert_array_equal(bits[40*i:40*(i+1)],decode(pick))
    ref=(p/'reference').read_text()
    truth=word(unpack(ref)[40*i:40*(i+1)])
    print(seed,i,z.lag,'prefix,pre',prefix,pre,'admission',[truth in w for w,_,_ in entries],
          'new leader',truth in new,'errors',[(truth^w).bit_count() for w in winners],
          'min margin,score',round(margin,6),round(scores.max(0).min(),6),
          'activated',accept,'end',out[3],outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    for s in [5310204,5320606,5310201,5311209]:
        inspect(s)
