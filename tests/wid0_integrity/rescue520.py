# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit fallback only after a 519 veto. Measure candidate availability
and how many alternatives pass native comparisons with stock."""
import numpy as np
from rival520 import panel, capture, inputs, refits, shift, offsets
from vote520 import read, terms, reductions
from gate516 import digits


def analyze(v,adj,native,depth=16):
    bank = shift(v)
    details = [refits(v,bank(k)) for k in offsets(v,adj,bank)[1:]]
    a,b = [int(top[0]) for top,_ in details]
    stock = digits(native[0])[1]
    if a!=b or np.array_equal(stock,v.d[a]):
        return None
    def evidence(j):
        full,omit = reductions(terms(*native[2:],stock,v.d[j])[-1])
        return [full,omit.min()]
    passes = all(ls[0][0]>ls[0][1:16].max() for _,(_,ls) in details)
    valid = passes and min(evidence(a))>0
    common = sorted((set(details[0][0][:depth]) & set(details[1][0][:depth])) - {a})
    def winners(top,models):
        ballot = np.array([top[leave[:depth].argmax(0)] for _,leave in models])
        return ballot
    x,y = [winners(*r) for r in details]
    # Counts in order: any win, both timings in the same model and
    # deletion, both timings and both models for the same deletion.
    ballots = []
    for j in common:
        matched = (x==j)&(y==j)
        ballots.append([int(((x==j)|(y==j)).sum()),int(matched.sum()),int(matched.all(0).sum())])
    return a,valid,np.asarray(common,dtype=int),np.asarray(ballots).reshape(-1,3),np.array(
        [evidence(j) for j in common]).reshape(-1,2)


def audit(t,i):
    z,adj = capture(t,i)
    r = analyze(inputs(z),adj,read(t,i))
    if r is None:
        return
    a,valid,common,ballots,scores = r
    ok = scores.min(1)>0
    print(t[0],t[2],i,int(z.errors[z.ini]),int(z.errors[a]),valid,len(common),int(ok.sum()),
          [(int(z.errors[j]),rows.tolist(),np.round(e,6).tolist())
           for j,rows,e in zip(common,ballots,scores) if rows[0] or z.errors[j]==0],flush=True)


if __name__=='__main__':
    for key,block in panel:
        audit(key,block)
