# SPDX-License-Identifier: GPL-3.0-or-later
"""Positive score favors first pass. Never feed a score back to the receiver."""
import json
from pathlib import Path
import numpy as np


def extract(samples):
    a,b = np.array([s[:2] for s in samples],int).T
    raw = np.array([[float.fromhex(x) for x in s[2:]] for s in samples]).reshape(40,-1,5)
    mask,x,y,u,v = raw.transpose(2,0,1)
    first, second = x+1j*y, u+1j*v
    same = a == b
    assert np.array_equal(first[same],second[same]) and not same.all()
    return same, mask, first, second


def support(samples, radius=8):
    same, mask, first, second = extract(samples)
    d = np.arange(40)[:,None] - np.arange(40)
    w = np.maximum(radius+1-abs(d),0)*(d!=0)
    scores = []
    for weights in (w,w*(d>0),w*(d<0)):
        weights = weights*same
        denom = weights.sum(axis=1)
        if not scores:
            absent = int(np.sum((~same) & (denom==0)))
        gain = (weights@first)/np.maximum(denom,1)[:,None]
        value = ((first-second)*gain.conj()).real*mask
        scores.append(value.sum())
    # Independent double-loop check on every common-training score.
    check = 0.
    for i in np.flatnonzero(~same):
        js = np.flatnonzero(same & (w[i]>0))
        if len(js):
            z = sum(w[i,j]*first[j] for j in js)/sum(w[i,j] for j in js)
            check += np.vdot(z,mask[i]*(first[i]-second[i])).real
    assert np.isclose(check,scores[0],atol=1e-10,rtol=1e-10)
    return [int(same.sum()),absent,*scores]


def cases(folder):
    for path in sorted(Path(folder).glob('[0-9]*')):
        want, words = json.loads(path.read_text())
        for i,(a,b,samples,q,alt) in enumerate(words):
            ref = want[40*i:40*i+40]
            if not ref or not samples:
                continue
            old,new = [sum(u!=v for u,v in zip(z,ref)) for z in (a,b)]
            yield path.name,i,old,new,samples,q,alt


if __name__ == '__main__':
    for seed,i,old,new,samples,q,alt in cases('common604'):
        print(seed,i,old,new,round(q,3),alt,*[round(x,4) for x in support(samples)])
        same,m,f,g = extract(samples)
        votes = (m*(abs(f)**2-abs(g)**2)).sum(axis=1)
        print("first votes", int(sum(votes > 0)), "of", int(sum(~same)))
