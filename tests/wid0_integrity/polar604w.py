# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate phase from amplitude at native residual frequency and timing."""
from pathlib import Path
import sys

import numpy as np
from carrier604v import MARK, build, observe, split, run, target


def crossed(a,b):
    """Magnitude of a with phase of b. Reject degenerate inputs."""
    if not (abs(a)>0 and abs(b)>0 and np.isfinite([a,b]).all()):
        raise ValueError('invalid gain')
    return abs(a)*(b/abs(b))


def check(root,base,prior,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    bank = [np.load(base/f'{m}.npz')['state'][9].copy() for m in (6,7)]
    h = [complex(*x[2:4]) for x in bank]
    for j,x in enumerate(bank):
        gain = crossed(h[j],h[1-j])
        x[2:4] = gain.real,gain.imag
    build(d/'src',instrument=lambda src:split(src,bank))
    for m in (6,7):
        path = base/f'wave{m}'
        native = run(t,order,path,True)[:2]
        with np.load(base/f'{m}.npz') as ref,np.load(prior/f'{m}-gain.npz') as gain:
            for idx,label,ctrl in ((m-6,'phase',gain),(7-m,'magnitude',ref)):
                # The 604v hook writes only h for flag 2.
                key = idx*8+2
                result = run(t,order+10*key,path,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,label,end=' ')
                z = observe(result,want)
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                expected = ref['state'][:10].copy()
                expected[9,2:4] = bank[idx][2:4]
                np.testing.assert_array_equal(z['state'][:10],expected)
                words = [l.split()[4] for l in result[2] if l.startswith('W604 ')]
                assert ''.join(w[-6:]+w[:-6] for w in words).find(MARK)==432
                assert not z['first'].size
                print('distance',len(set(z['bad'])^set(ctrl['bad'])),'same marker',z['end']==ctrl['end'])
                np.savez(d/f'{m}-{label}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
