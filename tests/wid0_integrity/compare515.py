# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare list reuse with guard514 on identical grids. Thread CPU
excludes capture and scoring labels. All gaps use observation energy."""
from trace515 import np, load, history, controls, fixture, Grid, chdir
from timing514 import cached, samples, pair, root
from explain514 import case
from common514 import common, smooth
from list514 import search, digits
from cross514 import shift, project, rank
from time import thread_time
from types import SimpleNamespace

def inputs(z):
    # The scorer discards the placeholder row. Exclude all reference data.
    return SimpleNamespace(count=z.count,lo=z.lo,hi=z.hi,skip=z.skip,g=z.g,
                           bank=z.bank,N=z.N,d=np.pad(z.d[:-1],((0,1),(0,0))),y=z.y[:2])

def offsets(z,adjacent,bank):
    t,y=zip(*adjacent)
    grid=np.arange(-2,2.1,.5)
    q=np.array([[project(z,A,v) for v in y] for A in map(bank,grid)])
    k=grid[q.argmax(0)]
    origin=t-k
    return np.array([k[1],t[1]-(origin[0]+origin[2])/2,t[1]-origin[0]-5120])

def existing(z,A):
    s,_,_=rank(z,A,lambda x:x)
    return int(s.argmax()),s

def expanded(z,A,k,adjacent,bank):
    x=[]
    for j,(tj,v) in enumerate(adjacent):
        d=tj-(adjacent[1][0]-k+(j-1)*5120)
        x.extend(common(z,bank(d),v))
    gain=smooth(z,np.array(x))
    y=z.y[1]
    bits,_,s=search(A*gain,y)
    return bits[s.argmax()],s/np.vdot(y,y).real

def run(z,adjacent,expand):
    start=thread_time()
    bank=shift(z)
    ks=offsets(z,adjacent,bank)
    pre=thread_time()-start
    if np.ptp(ks)>1:return ks,[],[],pre,pre
    choices=[]
    gaps=[]
    for k in ks:
        A=bank(k)
        winner,s=expanded(z,A,k,adjacent,bank) if expand else existing(z,A)
        assert np.isfinite(s).all()
        choices.append(winner)
        gaps.append(float(s.max()-np.partition(s,-2)[-2]))
    return ks,choices,gaps,pre,thread_time()-start

def summarize(z,results):
    # No labels consulted until both arms have made their choices.
    seed,fade,noise,snr,i=z.key
    ref=np.unpackbits(np.frombuffer(bytes.fromhex(fixture(seed)),dtype=np.uint8)).astype(int)
    truth=np.roll(ref[i*40:(i+1)*40],-6)
    assert np.array_equal(digits(truth[None])[0],z.d[-1])
    stock=int(z.errors[z.ini])
    report=[]
    selected=[]
    for expand,(ks,w,gaps,pre,total) in enumerate(results):
        take=len(w)==3 and min(gaps)>0 and np.all(np.array(w)==w[0])
        ids=digits(np.array(w)) if expand and w else z.d[w]
        errors=[int((u!=truth).sum()) if expand else int(z.errors[u]) for u in w]
        selected.append(ids[0] if take else z.d[z.ini])
        report.append([errors,errors[0] if take else stock,round(min(gaps),8) if gaps else None,
                       round(pre,4),round(total,4)])
    assert np.array_equal(results[0][0],results[1][0])
    print(seed,noise,i,stock,np.round(ks,4).tolist(),report,'same',np.array_equal(*selected),flush=True)
    return [r[1]-stock for r in report]

def compare(z,adjacent):
    receiver=inputs(z)
    assert np.max(abs(receiver.y[1]-adjacent[1][1]))<1e-10
    return summarize(z,[run(receiver,adjacent,flag) for flag in (False,True)])

def previous(n):
    if n in pair:z=cached(n)
    else:
        assert n==case[2]
        with chdir(root):z=Grid(case,8)
    return z,[samples(n,i)[:2] for i in range(7,10)]

if __name__=='__main__':
    for n in (*pair,case[2]):compare(*previous(n))
    for t in history+controls:
        for i in range(t[4],t[5]+1):compare(*load(t,i))
