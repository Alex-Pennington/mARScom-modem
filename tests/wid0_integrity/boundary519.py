# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress the frozen decision with adjacent window widths and paired
deletions. Split same-symbol effects from differing-symbol effects."""
import numpy as np
from own519 import inputs, capture, read, decide, terms, reductions, cases
from pair518 import evidence, deletion

gain = ((5192291,5191425,5193006,3,8,8),8)
partial = ((5182388,5181429,5196006,2,8,8),8)


def audit(t, i):
    z, adj = capture(t, i)
    native = read(t, i)
    j, label, gaps = decide(inputs(z), adj, native)
    if j is None:
        print(t[0], t[2], i, label, flush=True)
        return
    s, d = z.d[z.ini], z.d[j]
    _, _, corr, used = native
    print(t[0], t[2], i, int(z.errors[z.ini]), int(z.errors[j]), label,
          'LS', min(gaps)>0, 'extra', int(used.sum()-40),
          'prior', evidence(corr,used,s,d).sum(1).round(7).tolist(),
          deletion(corr,used,s,d).min(1).round(7).tolist(),flush=True)
    for width in (7,8,9):
        scores = terms(corr,used,s,d,width,audit=True)
        full, omit = reductions(scores[-1])
        kind,k = np.unravel_index(omit.argmin(), omit.shape)
        # A joint deletion omits k from training and evaluation.
        both = scores[:,k+1].copy()
        both[:,k] = 0
        np.testing.assert_allclose(both[-1].sum(),omit[2,k],atol=1e-12,rtol=0)
        print(width,'full',round(float(full),8),'minimum',round(float(omit.min()),8),
              'type, index',int(kind),int(k),'joint',both.sum(1).round(8).tolist(),
              'same/different',np.round([both[-1,s==d].sum(),both[-1,s!=d].sum()],8).tolist(),
              flush=True)
        if width == 8:
            print('base',scores[:,0].sum(1).round(8).tolist(),
                  'minima',omit.min(1).round(8).tolist(),'where',omit.argmin(1).tolist(),
                  'fails',(omit<=0).sum(1).tolist(),flush=True)


if __name__ == '__main__':
    for key, block in [gain, partial, *cases]:
        audit(key, block)
