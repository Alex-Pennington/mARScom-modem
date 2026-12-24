# SPDX-License-Identifier: GPL-3.0-or-later
"""Test sensitivity to independent interval noise scales on the fixed
top 16 plus stock at each timing. Require both exact ranks on 5196006
and 5153008, all earlier accepted repairs and all exposed exact controls."""
import numpy as np
from rank519 import gain, partial, cases, inputs, read, capture, weights, shift, rank, offsets


def losses(corr, used, paths):
    # Each interval has four complex observations per selected finger.
    # Profile a separate Gaussian variance after fixing leave-one-out gains.
    x = corr[np.arange(40),:,paths]
    g = weights()[0] @ x
    error = (abs(corr)**2).sum(-1) + abs(g)**2 - 2*(x*g.conj()).real
    energy = (error*used).sum(-1)
    count = 4*used.sum(-1)
    assert np.all(energy>0)
    return np.stack([energy, count*np.log(energy/count)])


def audit(t,i):
    z,adj = capture(t,i)
    v = inputs(z)
    _,_,corr,used = read(t,i)
    bank = shift(v)
    for k in offsets(v,adj,bank)[1:]:
        raw = rank(v,bank(k),lambda x:x)[0]
        top = np.argsort(-raw)[:16]
        choices = np.unique(np.r_[top,z.ini])
        row = losses(corr,used,v.d[choices])
        total = row.sum(2)
        winners = choices[total.argmin(1)]
        exact = np.flatnonzero(z.errors[choices]==0)
        ranks = []
        if len(exact):
            j = exact.item()
            ranks = (1+(total<total[:,j,None]).sum(1)).tolist()
        print(t[0],t[2],i,'errors stock, raw, squared, profile',
              z.errors[[z.ini,top[0],*winners]].tolist(),'ranks',ranks,flush=True)


if __name__=='__main__':
    for key, block in [partial,gain,*cases]:
        audit(key,block)
