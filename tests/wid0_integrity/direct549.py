# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify a failing deletion by direct restricted covariance solves.
Check the exact channel under identical omissions. Diagnostics only.
"""
from dataclasses import replace
import numpy as np
from scipy.linalg import toeplitz, solveh_banded
from margin549 import (TRIAL, FLIP, prepare, pairs, archive, nominate, replay,
                       generate, sample, models, Metric, impulse, LOAD, encode)
from stability549 import gains, removals
from kernel547 import design, features, times, white


def direct(z,y,f,prior,side,drop,training):
    idx = np.arange(len(y))
    k = idx+z.start
    train = (idx//96%2==side)&(idx%96>=z.guard)&(idx%96<96-z.guard)
    if drop is not None:
        train &= (k<64*drop-z.guard)|(k>=64*(drop+1)+z.guard)
    a = np.column_stack([design(training,times(z)),y])
    v = features(times(z))
    g = np.zeros((len(y),2),complex)
    for j in range(40):
        test = (idx//96%2!=side)&(k//64==j)
        if not test.any():
            continue
        mask = train&((k<64*j-z.guard)|(k>=64*(j+1)+z.guard))
        pieces = [a[mask&(k//64==b)] for b in range(40)]
        data = np.vstack([white(len(block),f)@block for block in pieces if len(block)])
        normal = prior[0]+data.conj().T@data
        normal[:-1,:-1] += prior[1]*np.eye(len(normal)-1)
        beta = np.linalg.solve(normal[:-1,:-1],normal[:-1,-1])
        g[test] = v[test]@beta.reshape(2,-1).T
    return g


def independent(idx,f,resid):
    # Assemble the retained matrix from its lag sequence, independently
    # of the original selected inverse and the Schur update.
    h = impulse()[9600-33:9600+513]
    c = np.zeros(len(resid[0]),complex)
    for i in range((len(h)+1)//2):
        c[i] = np.vdot(h[:len(h)-2*i],h[2*i:])*np.exp(-2j*np.pi*f*i/4800)
    c /= c[0].real
    c[0] += LOAD
    dense = toeplitz(c)[np.ix_(idx,idx)]
    a = np.zeros((273,len(idx)),complex)
    for i in range(len(a)):
        a[i,:len(idx)-i] = dense.diagonal(-i)
    x = resid[:,idx]
    val = (x.conj()*solveh_banded(a,x.T,lower=True).T).real.sum(1)
    return val[1]-val[0]


def oracle_omits(m,resid):
    # Invert once, then remove each held-out interval exactly.
    from scipy.linalg import cho_solve_banded
    r = resid[:,m.idx]
    precision = cho_solve_banded((m.ch,True),np.eye(len(m.idx)))
    v = r@precision.T
    cost = (r.conj()*v).real.sum(1)
    out = []
    for j in range(40):
        b = np.flatnonzero(m.group==j)
        u = v[:,b]
        adjust = np.linalg.solve(precision[np.ix_(b,b)],u.T).T if len(b) else u
        reduced = cost-(u.conj()*adjust).real.sum(1)
        out.append(reduced[1]-reduced[0])
    return np.array(out)


def check():
    prepare()
    p = next(p for p in pairs() if p.seed==TRIAL)
    h = archive(p)
    bank,_,f,rot,prior = h
    _,_,sd,g,carrier,t = replay(p)
    grid = g[0]+sd*sample(generate([5481007])[1][0],carrier,t)
    pick = nominate(p,h,grid)[0]
    words = [pick,pick^(1<<FLIP)]
    _,_,_,wave,_,_ = replay(replace(p,before=pick,after=words[1]))
    np.testing.assert_allclose(wave[1],g[0],atol=1e-8)
    for (z,_,_),j in zip(bank,(1,0,2)):
        y = grid[j]*rot
        for side in (0,1):
            m = Metric(z,side,f,rot)
            oracle = y-wave[1:,j]*rot
            o = oracle_omits(m,oracle)
            print(j,side,'oracle failures',int((o<=1e-7).sum()),
                  'worst',int(o.argmin()),round(o.min(),4),flush=True)
            if j!=1 or side:
                continue
            gain = gains(z,y,f,prior,side)
            nominal,omit = removals(m,z,y,gain,words)
            common = z.bank.mean(1).sum(0).T
            x = models(z,words)[0]
            for k in (None,30,23,1):
                idx = m.idx if k is None else m.idx[m.group!=k]
                old = nominal if k is None else omit[k,1]
                fit = direct(z,y,f,prior,side,k,common)
                np.testing.assert_allclose(fit,gain[40 if k is None else k],atol=1e-9)
                score = independent(idx,f,y-(x*fit).sum(2))
                np.testing.assert_allclose(old,score,atol=1e-7)
                exact = independent(idx,f,oracle)
                if k is not None:
                    np.testing.assert_allclose(exact,o[k],atol=1e-7)
                print('drop',k,'direct and oracle',round(score,4),round(exact,4),flush=True)


if __name__=='__main__':
    check()
