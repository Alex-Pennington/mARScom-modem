# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional state-rank audit on fixed 547 draws. No receiver changes.
Targets are post-selection diagnostic labels, never used to generate lists.
"""
from time import process_time
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
from controls547 import root, stock, passes
from support547 import (prepare, pairs, replay, generate, sample, archive,
                        baseline, reference, predict, closed, bits)
from kernel547 import times, white
from list514 import outputs, digits, paths
from digit547 import objectives


def fixtures(draws=((5350501,5471002),(5410501,5471003),
                    (5410501,5471004),(5411502,5472003))):
    prepare()
    known = {p.seed:p for p in pairs() if p.block==4}
    for seed,number in draws:
        if seed not in known:
            _,a,b = passes(seed,4,root,'stock')
            known[seed] = SimpleNamespace(seed=seed,block=4,
                z=stock.grid(seed,4,root,'stock'),before=a,after=b)
        p = known[seed]
        h = archive(p)
        _,_,sd,g,f,t = replay(p)
        noise = sd*10**.1*sample(generate([number])[1][0],f,t)
        yield number,p,h,g[0],noise


def quadratic(z,y):
    v = np.polynomial.legendre.legvander(times(z),2)
    a = (z.bank.mean(1).sum(0).T[:,:,None]*v[:,None,:]).reshape(len(y),-1)
    return v@np.linalg.lstsq(a,y,rcond=None)[0].reshape(2,-1).T


def score(z,y,g,f=None):
    x = (z.bank*g.T).sum(2)
    delta = x-x.mean(1,keepdims=True)
    err = y-x.mean(1).sum(0)
    if f is None:
        return (2*(delta.conj()*err).real-abs(delta)**2).sum(2)
    q = np.zeros((40,4))
    for i in range(40):
        m = (z.start+np.arange(len(y)))//64==i
        e = err[m]-delta[i][:,m]
        q[i] = -(abs(white(m.sum(),f)@e.T)**2).sum(0)
    return q


# The second coded bit at a trellis step is not the low bit of
# the first bit's digit. Keep their two distinct interleaved indices.
ORDER = np.arange(80)*11%80
REG = np.arange(128).reshape(64,2)
OUT = np.stack(outputs(REG),axis=-1)
DEST = REG%64


def state_of(w):
    return int(bits(w)[-6:] @ (1<<np.arange(5,-1,-1)))


def bound(q,joint):
    # Form an additive upper bound. For joint scores raise just one
    # cell until both diagonal sums are equal. Debit its exact slack
    # when the second bit of this digit becomes known.
    a,b,c,d = q.T
    if joint:
        table = q.copy()
        gap = a+d-b-c
        idx = np.where(gap>0,np.where(b<c,1,2),np.where(a<d,0,3))
        table[np.arange(40),idx] += abs(gap)
        a,b,c,d = table.T
        ll = np.stack([a-c,a-b],axis=1)
        const = a.sum()-ll.sum()/2
        slack = table-q
    else:
        ll = np.stack([np.maximum(a,b)-np.maximum(c,d),
                       np.maximum(a,c)-np.maximum(b,d)],axis=1)
        const = 0.
        slack = np.zeros_like(q)
    metric = np.einsum('sbk,tk->tsb',1-2*OUT,ll.ravel()[ORDER].reshape(40,2))/2
    return metric,slack,const


def rank(q,w,joint,cap=1500000,*,start=None,free=34):
    """Strict rank among all 2**34 words in one tail-biting state.
    Exact suffix bounds for additive costs. Refuse incomplete searches.
    """
    if start is None:
        start = state_of(w)
    d = digits(bits(w)[None])
    goal = objectives(q,d)[2 if joint else 0].sum()
    metric,slack,const = bound(q,joint)
    if free<34:  # small exact verification fixtures only
        assert start==state_of(w)
        for j in range(free,34):
            metric[j,:,1-bits(w)[j]] = -np.inf
    suffix = np.full((41,64),-np.inf)
    suffix[40,start] = 0.
    for i in reversed(range(40)):
        suffix[i] = (metric[i]+suffix[i+1,DEST]).max(1)
    # Store the partial high/low planes separately, 40 bits per plane.
    s = np.array([start])
    value = np.array([const])
    hi = lo = np.zeros(1,dtype=np.int64)
    inv = np.argsort(ORDER)
    width = 1
    for i in range(40):
        v = value[:,None]+metric[i,s]
        parent,bit = np.where(v+suffix[i+1,DEST[s]]>=goal-1e-8)
        if not len(parent):
            assert start!=state_of(w)
            return 1,width
        value = v[parent,bit]
        step = REG[s[parent],bit]
        s = step%64
        if joint:
            hi,lo = hi[parent],lo[parent]
            for k in (0,1):
                pos = ORDER[2*i+k]
                j = pos//2
                plane = (hi,lo)[pos%2]
                plane |= OUT.reshape(128,2)[step,k]<<j
                if inv[pos^1] < 2*i:
                    digit = 2*((hi>>j)&1)+((lo>>j)&1)
                    value -= slack[j,digit]
            use = value+suffix[i+1,s]>=goal-1e-8
            s,value,hi,lo = s[use],value[use],hi[use],lo[use]
        width = max(width,len(s))
        if width>cap:
            raise RuntimeError(('frontier cap',i,width))
    assert np.all(s==start) and (abs(value-goal)<1e-8).sum()==int(start==state_of(w))
    return 1+int((value>goal+1e-8).sum()),width


def first_cut(q,w):
    """First depth at which two prefixes already dominate at equal state."""
    metric,_,_ = bound(q,False)
    s = state_of(w)
    values = np.full((64,2),-np.inf)
    values[s,0] = truth = 0.
    for i,b in enumerate(bits(w)):
        truth += metric[i,s,b]
        s = DEST[s,b]
        x = (values[:,:,None]+metric[i,:,None,:]).transpose(0,2,1)
        values = np.sort(x.reshape(2,64,2).transpose(1,0,2).reshape(64,4))[:,2:]
        if values[s,0]>truth+1e-8:
            return i+1
    return 0


def original(p,h,y):
    captured = []
    def record(q,n):
        captured.append(q)
        return paths(q,n)
    with patch('freeze543.paths',record):
        pools = baseline(p,h,y)
    assert len(captured)==len(pools)==8
    return pools,captured


def run():
    for number,p,h,signal,noise in fixtures():
        start = process_time()
        null = number==5472003
        grid = noise if null else signal+noise
        bank,old,f,rot,prior = h
        pools,raw = original(p,h,grid)
        models = [bank[k][0] for k in (1,0,2)]
        hist = [predict(z,grid[j]*rot,f,prior) for j,z in enumerate(models)]
        # Use the frozen joint center winner as a decoy label on noise.
        union = np.unique(np.concatenate(pools+[closed(q)[0] for q,g in hist]))
        d = digits((union[:,None]>>np.arange(40))&1)
        target = int(union[hist[1][0][np.arange(40),d].sum(1).argmax()])
        if not null:
            assert target==reference(p.seed,4)
        state = state_of(target)
        print(number,'null' if null else 'signal',len(union),flush=True)
        for k,(pool,q) in enumerate(zip(pools,raw)):
            j = k//2 if k<6 else 1
            z = (p.z,models[j])[k%2]
            y = grid[j] if k<6 else grid[j]*old
            np.testing.assert_allclose(score(z,y,quadratic(z,y)),q,atol=1e-8,rtol=0)
            if null:
                # Noise has no truth. Give lower bounds for a specific
                # false winner using 4096 words plus the two survivors.
                ws = np.unique(np.r_[target ^ np.arange(4096),pool[2*state:2*state+2]])
                dd = digits((ws[:,None]>>np.arange(40))&1)
                v,_,u = objectives(q,dd)
                m,r = [1+int((a.sum(1)>a[ws==target].sum()+1e-8).sum()) for a in (v,u)]
                assert min(m,r)>2
                size = 'lower bounds'
            else:
                m,_ = rank(q,target,False)
                r,size = rank(q,target,True)
            cut = first_cut(q,target)
            assert (target in pool)==(cut==0)
            if not null:
                assert (m<=2)==(cut==0)
            a = pool[2*state:2*state+2]
            assert all(state_of(int(w))==state for w in a)
            # Compare truth with the two survivors of the same state.
            ds = digits((np.r_[a,target][:,None]>>np.arange(40))&1)
            joint = q[np.arange(40),ds].sum(1)
            post = 1+int((joint[:2]>joint[2]+1e-8).sum())
            print(k,'max/joint/post/cut/peak',m,r,post,cut,size,flush=True)
        print('CPU',round(process_time()-start,3),flush=True)


if __name__=='__main__':
    run()
