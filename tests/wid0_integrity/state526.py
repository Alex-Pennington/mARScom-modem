# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow test of direct quadratic ranking within one refined survivor per state."""
import numpy as np
from audit525 import passes,read,root
from trend526 import profile


def test(z):
    w=passes(z)[1].reshape(64,24)[:,0]
    assert z.initial in w and len(set(w))==64
    s=profile(z,w,z.y)/(abs(z.y)**2).sum(1)[:,None]
    best=w[s.argmax(1)]
    rank=1+int((s[1]>s[1,w==z.truth].item()).sum()) if z.truth in w else None
    print(z.seed,int(z.full[1]),'rank',rank,'initial stock left center right best-timing errors',
          [(int(x)^z.truth).bit_count() for x in (z.initial,z.stock,*best,best[s.max(1).argmax()])],
          'best alignment',int(s.max(1).argmax())-1,flush=True)


if __name__=='__main__':
    for p in sorted(root.glob('*.*.3')):
        test(read(*map(int,p.name.split('.')[:2])))
