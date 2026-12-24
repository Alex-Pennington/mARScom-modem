# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace LS sensitivity and test a veto for a stable pair of contenders.
Use only the two nominal timing lists and observed native correlations."""
from vote520 import panel, read, capture, inputs, terms, reductions
from rival520 import refits, shift, offsets
from gate516 import digits
import numpy as np

more = [((5152585,5151157,n,s,6,7),i) for n,s in
        [(5153008,2.9),(5153008,3.1),(5203007,3),(5203008,3)] for i in (7,6)]
fresh = [((5202481,5201303,5203004,4,5,5),5),
         ((5202558,5201351,5203005,2,8,8),8),
         *(( (5202595,5201328,5203006,3,7,8),i) for i in (7,8))]


def inspect(t,i):
    z,adj = capture(t,i)
    v = inputs(z)
    bits,_,corr,used = read(t,i)
    stock = digits(bits)[1]
    bank = shift(v)
    ks = offsets(v,adj,bank)[1:]
    two = [refits(v,bank(k)) for k in ks]
    a,b = two[0][0][:2]
    if a!=two[1][0][0] or np.array_equal(v.d[a],stock):
        return
    def support(j):
        full,omit = reductions(terms(corr,used,stock,v.d[j])[-1])
        return [full,omit.min()]
    margins = np.array([support(a),support(b)])
    ls = []
    pair = True
    outcomes = []
    for top,models in two:
        pair &= b==top[1]
        for full,leave in models:
            pair &= full[:2].min()>full[2:16].max()
            pair &= np.all(leave[:2].max(0)>leave[2:16].max(0))
            outcomes.append(top[leave[:16].argmax(0)])
        ls.append(models[1][0][0]-models[1][0][1:16].max())
    agreed = np.flatnonzero((np.array(outcomes)==b).all(0))
    valid = min(ls)>0 and margins[0].min()>0
    veto = pair and len(agreed)>0 and margins[1].min()>0
    print(t[0],t[2],t[3],i,z.errors[[z.ini,a,b]].tolist(),bool(valid),bool(veto),
          bool(pair),agreed.tolist(),np.round(ks,6).tolist(),np.round(ls,8).tolist(),
          np.round(margins,6).tolist(),flush=True)


if __name__=='__main__':
    for t,i in [*more,*fresh,*panel]:
        inspect(t,i)
