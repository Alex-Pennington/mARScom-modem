# SPDX-License-Identifier: GPL-3.0-or-later
"""Only consider the other member of a two-word contest if 519
rejected an otherwise qualified proposal on unpenalized fit alone."""
import numpy as np
from gate516 import digits, unpack
from vote520 import terms, reductions, panel, capture, inputs, read, decide
from rival520 import refits, shift, offsets


def choose(v,adj,native):
    stock = digits(native[0])[1]
    def supported(j):
        full,omit = reductions(terms(*native[2:],stock,v.d[j])[-1])
        return full>0 and omit.min()>0
    a,label,gaps = decide(v,adj,native)
    if a is None:
        return None,label
    if not supported(a):
        return None,'native veto'
    if min(gaps)>0:
        return a,'519'
    if max(gaps)<=0 or min(gaps)==0:
        return None,'no LS split'
    # Require one common second place in ridge, the same top two in
    # LS, and no third winner in any single-interval refit.
    bank = shift(v)
    runner = None
    for k in offsets(v,adj,bank)[1:]:
        top,models = refits(v,bank(k))
        assert top[0]==a
        if runner is None:
            runner = int(top[1])
        if top[1]!=runner:
            return None,'runner split'
        for full,leave in models:
            if min(full[:2])<=max(full[2:16]) or full[0]==full[1]:
                return None,'third on full'
            if np.any(leave[:2].max(0)<=leave[2:16].max(0)):
                return None,'third on deletion'
    if not supported(runner):
        return None,'runner veto'
    return runner,'fallback'


def select(v,adj,native):
    j,label = choose(v,adj,native)
    print('choice',label,flush=True)
    if j is None:
        return None,label
    # gate516 arms 1 and 2 include fallback. Arm 3 is unchanged 519.
    return unpack(v.d[j]),'accept' if label=='519' else 'fallback'


if __name__=='__main__':
    for t,i in panel:
        z,adj = capture(t,i)
        j,label = choose(inputs(z),adj,read(t,i))
        print(t[0],t[2],i,int(z.errors[z.ini]),label,
              int(z.errors[j if j is not None else z.ini]),flush=True)
