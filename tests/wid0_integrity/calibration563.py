# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint earlier agreement transfer: innovation-only variance / history discount.

Use the 554/558 authorized archived synthetic workspace; do not add archived
raw material to Git. This is a diagnostic at known geometry, not admission.
No disputed target, rival, payload truth or post-prefix labels in selection or
fitting. Freeze selection, method and gate before evaluating held residuals.
"""
from time import process_time
from types import SimpleNamespace
import json
import numpy as np
from scipy.linalg import solve
from calibration558 import (root, passes, basis_order, record, verify_noise,
    quadratic_scale, helper, train, directions, vector, noise_variance, CASES)

# Keep exact geometry of 558; select all eligible distinct archives, using
# the earliest full B1/B2/B3 prefix; B0/B1/B2 only if B1/B2/B3 unavailable.
# Require prior contiguous three-pass agreement through the held word.
EXCLUDE = {s for s,_ in CASES}
WINDOWS = ((1,2,3),(0,1,2))

def choose():
    eligible=[]
    for d in sorted(root.iterdir()):
        if not d.is_dir() or not d.name.isdigit() or int(d.name) in EXCLUDE:
            continue
        if not (d/'receiver').exists():continue
        # Only simulator settings are used, not payload decisions.
        spec,*_=json.loads((d/'receiver').read_text())
        if tuple(spec[2:4]+spec[5:9])!=(75,20,0,450,2550,'dual'):
            continue
        seed=int(d.name)
        # Even the window selection reads only agreement/geometry of the
        # earliest contiguous prefix, never the disputed later outcomes.
        for ix in WINDOWS:
            if not all((d/f'stock.{b}').exists() for b in range(ix[-1]+1)):
                continue
            meta=[np.fromfile(d/f'stock.{b}',count=7) for b in range(ix[-1]+1)]
            if any(len(set(passes(seed,b,root,'stock')))!=1 for b in range(ix[-1]+1)):
                continue
            if any(meta[b][1]>=0 or meta[b][4]!=2496 for b in ix):
                continue
            quality=min(meta[b][5] for b in ix[:2])
            eligible.append((seed,ix,float(quality)))
            break
    # Two highest measured training-prefix native quality values designate
    # easier relative controls; never choose by held residual or true label.
    eligible.sort(key=lambda x:(x[2],x[0]))
    return eligible

def result_arrays(recs,held,fit,pro,scale,power):
    normals,H,beta=fit
    A=vector(held.X)
    err=vector(held.y)-A@beta
    out=[]
    for _,v in pro:
        E=A.T@v
        h=solve(H,E,assume_a='pos')
        coeff=[T.T@h for T,_,_ in normals]
        B=E-sum(vector(r.X).T@c for r,c in zip(recs,coeff))
        gain=.5*power*(B@B)
        noise0=scale*noise_variance(held.noise,v)
        noisehist=scale*sum(noise_variance(r.noise,c) for r,c in zip(recs,coeff))
        out.append((float(v@err),noise0,noisehist,gain))
    o=np.asarray(out)
    assert np.all(np.isfinite(o)) and np.all(o[:,1]>0) and np.all(o[:,2:]>=0)
    return o

def score(a,v=None):
    e=a[:,0]
    if v is None:v=a[:,1:].sum(1)
    assert np.all(v>0)
    return np.array([np.sqrt(np.mean(e*e)),np.mean(e*e/v),
                     .5*np.mean(np.log(v)+e*e/v),np.mean(np.sqrt(v))])

def weighted(recs,scale,power,w):
    # Discount precision of older word based on training-prefix innovation.
    # The actual weighted T is propagated, so noise is not iid/independent
    # within words. Cross-word guard is verified independently.
    base=[helper(r,r.X) for r in recs]
    normals=[(q*T,q*H,q*y) for q,(T,H,y) in zip(w,base)]
    H=sum(n[1] for n in normals)+scale/power*np.eye(recs[0].X.shape[1])
    rhs=sum(n[2] for n in normals)
    return normals,H,solve(H,rhs,assume_a='pos')

def run():
    order=basis_order()
    cases=choose()
    print('eligible sequence count',len(cases),flush=True)
    assert len(cases)>=4
    allout=[]
    for ix,(seed,words,quality) in enumerate(cases):
        t=process_time();freq=None; rec=[]
        # Freeze coordinate/features for all arms, from oldest lock.
        for b,relative in zip(words,(-4,-2,0)):
            r=record(seed,b,relative,freq,order)
            freq=r.freq;rec.append(r)
        for a,b in zip(rec,rec[1:]):
            assert np.floor(b.coords[b.keep][0])-np.floor(a.coords[a.keep][-1])>546
        for r in rec:verify_noise(r)
        s0,p0=quadratic_scale(rec[0])
        history=train(rec[:1],s0,p0)
        pro0=list(directions(rec[1],history[-1]))
        iv=result_arrays(rec[:1],rec[1],history,pro0,s0,p0)
        # Prior component inflation only. Training-only method of moments:
        # E[e² - direct and propagated noise] / predicted gain variance.
        # Never shrink; no held data or old 558/559 outcomes used.
        k=max(1.,float((iv[:,0]**2-iv[:,1]-iv[:,2]).sum()/iv[:,3].sum()))
        assert np.isfinite(k)
        sc,pw=quadratic_scale(rec[1])
        near=train(rec[1:2],sc,pw)
        two=train(rec[:2],sc,pw)
        # Directions fixed from nearest prediction and observed agreed
        # held bits, never fitted to held residual. Same directions all arms.
        pro=list(directions(rec[2],near[-1]))
        a=result_arrays(rec[1:2],rec[2],near,pro,sc,pw)
        b=result_arrays(rec[:2],rec[2],two,pro,sc,pw)
        ad=weighted(rec[:2],sc,pw,(1/k,1.))
        c=result_arrays(rec[:2],rec[2],ad,pro,sc,pw)
        # Candidate 1: retain nearest point forecast, inflate its gain
        # uncertainty; candidate 2: discount older map and prevent prior
        # overconfidence by k-inflation plus nearest marginal variance floor.
        va=a[:,1:].sum(1)
        vb=b[:,1:].sum(1)
        vinf=a[:,1]+a[:,2]+k*a[:,3]
        vc=np.maximum(va,c[:,1]+c[:,2]+k*c[:,3])
        scores=[score(a,va),score(b,vb),score(a,vinf),score(c,vc)]
        # No worsening in each fixed bit-direction absolute projection,
        # RMS and NLL; z² in [.5,2] on each sequence; nearest is comparator.
        # These are conservative, not independent trials or actual bit errors.
        bitreg=[0,int(np.sum(abs(b[:4,0])>abs(a[:4,0])+1e-9)),0,
                  int(np.sum(abs(c[:4,0])>abs(a[:4,0])+1e-9))]
        ok=[bool(s[0]<=scores[0][0]+1e-9 and .5<=s[1]<=2 and
                 s[2]<=scores[0][2]+1e-9 and not n) for s,n in zip(scores,bitreg)]
        row=dict(case=ix+1,window=list(words),easy_relative=ix>=len(cases)-2,
                 innovation_k=k,innovation_score=score(iv).tolist(),
                 scores=[x.tolist() for x in scores],bitreg=bitreg,gate=ok,
                 shrink_two=int(np.sum(vb<va)),cpu=process_time()-t)
        allout.append(row)
        print('AG563',json.dumps(row),flush=True)
    gate=np.asarray([r['gate'] for r in allout],bool).sum(0)
    print('passed per arm of',len(allout),gate.tolist(),flush=True)

if __name__=='__main__':run()
