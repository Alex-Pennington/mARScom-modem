# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Rebuild both width-24 lists with perfect knowledge
of selected dibits. Keep gain, tracking, masks and observations fixed."""
from copy import copy
import numpy as np
from pairs521 import capture, read, generated, fresh, payloads
from soft521 import inputs, score_truth, binary


def regenerate(v,native,exact,cols):
    mask = np.array(cols)
    signs = 1-2*binary(exact[None]).astype(int).reshape(40,2)
    def keep(d):
        return d[(d[:,mask]==exact[mask]).all(1)]
    blocks = [keep(v.d[:-1])]
    sizes = []
    for scores in native[1]:
        ll = scores.copy().reshape(40,2)
        # A violation costs more than all other coordinates can supply.
        ll[mask] = signs[mask]*(2*np.abs(ll).sum())
        _,d,_ = generated(ll)
        blocks.append(keep(d))
        assert len(blocks[-1])==len(d)
        sizes.append(int((d==exact).all(1).sum()))
    out = copy(v)
    union = np.unique(np.vstack(blocks),axis=0)
    out.N = len(union)
    out.d = np.vstack([union,v.d[-1:]])
    return out,sizes,len(blocks[0])


def inspect(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    exact = z.d[-1]
    v = inputs(z)
    for cols in [[27,38],[29,38],[15,28,38],[23,28,38]]:
        x,hits,old = regenerate(v,native,exact,cols)
        ranks,coded,errors = score_truth(x,adj,native,exact)
        assert hits[1] and ranks
        print(cols,'first/refined',hits,'old/total',old,x.N,
              'rank/coded/payload',ranks,coded,errors,flush=True)


if __name__=='__main__':
    inspect(*fresh[0])
