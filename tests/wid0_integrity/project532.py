# SPDX-License-Identifier: GPL-3.0-or-later
"""Candidate admission only. Profile two smooth complex gains using the
common Walsh component. Rerank closed paths by full waveform residual."""
from unittest.mock import patch
from time import process_time
import numpy as np
import map529
from joint532 import bank,root,word,unpack
from list514 import paths
from audit525 import matrix
from verify529 import metrics


def project(z,j,degree=2):
    y=z.y[j]
    v=np.polynomial.legendre.legvander((np.arange(len(y))+z.start+.5)/1280-1,degree)
    mean=z.bank.mean(axis=1).sum(axis=0).T
    a=(mean[:,:,None]*v[:,None,:]).reshape(len(y),-1)
    g=np.linalg.lstsq(a,y,rcond=None)[0].reshape(2,-1)@v.T
    X=(z.bank*g).sum(axis=2)
    mu=X.mean(1,keepdims=True)
    residual=y-mu.sum(0)
    delta=X-mu
    q=(2*(delta.conj()*residual).real-abs(delta)**2).sum(2)
    np.testing.assert_allclose(a@np.linalg.lstsq(a,y,rcond=None)[0],mu.sum(0)[0],atol=1e-10,rtol=0)
    bits,digits,scores=paths(q,24)
    words=bits@(1<<np.arange(40))
    # Residual after adding all 40 symbols together, gains held fixed.
    xx=X.reshape(160,-1)
    rows=np.zeros((len(words),160))
    rows[np.arange(len(words))[:,None],4*np.arange(40)+digits]=1
    value=((2*(xx.conj()@y).real-rows@(xx.conj()@xx.T).real)*rows).sum(1)
    k=value.argmax()
    pred=(matrix(z,words[k])*g.T).sum(1)
    np.testing.assert_allclose(value[k],np.vdot(y,y).real-np.vdot(y-pred,y-pred).real,atol=1e-9,rtol=0)
    return words,int(words[scores.argmax()]),int(words[k])


def report(seed,i,d,folder=bank):
    with patch.object(map529,'root',folder):
        z=map529.grid(seed,f'lag{d}',i)
    start=process_time()
    rows=[project(z,j) for j in range(3)]
    winners={w for _,s,t in rows for w in (s,t)}
    score={w:metrics(z,w)[3:] for w in winners}
    picks=[max(winners,key=lambda w:score[w][j]) for j in range(3)]
    ref=unpack((root/str(seed)/'reference').read_text())
    truth=word(ref[40*i:40*(i+1)])
    def loss(w):
        return (truth^w).bit_count()
    print(seed,i,d,'admitted, nearest, additive, waveform',
          [(truth in ws,min(map(loss,ws)),loss(s),loss(t)) for ws,s,t in rows],
          'predict errors',list(map(loss,picks)),'CPU s',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    from lag531 import dest
    for d in [-10,-11]:
        for i in [5,6]:
            report(5320602,i,d)
        for s,i in [(5311203,3),(5311203,4),(5320603,2)]:
            report(s,i,d,dest)
