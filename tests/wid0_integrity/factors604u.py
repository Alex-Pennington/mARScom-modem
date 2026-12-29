# SPDX-License-Identifier: GPL-3.0-or-later
"""Fill only missing word-9 state combinations from 604q."""
from pathlib import Path
import sys

import numpy as np
from word604q import EXPECTED, MARK, observe, run, target


def check(root,base,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    for m in (6,7):
        donor = 13-m
        path = base/f'wave{m}'
        native = run(t,order,path,True)[:2]
        with np.load(base/f'{m}.npz') as ref,np.load(base/f'{donor}.npz') as other:
            assert ref['bad'].tolist()==([] if m==6 else EXPECTED)
            for family in (1,2,5,6):
                key = (donor-6)*8+family
                result = run(t,order+10*key,path,True,exe=base/'trial/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,family,end=' ')
                z = observe(result,want)
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                expected = ref['state'][:10].copy()
                for flag,idx in [(1,0),(2,slice(1,4)),(4,slice(4,None))]:
                    if family&flag:
                        expected[9,idx] = other['state'][9,idx]
                np.testing.assert_array_equal(z['state'][:10],expected)
                words = [l.split()[4] for l in result[2] if l.startswith('W604 ')]
                assert ''.join(w[-6:]+w[:-6] for w in words).find(MARK)==432
                assert not z['first'].size
                np.savez(d/f'{m}-{family}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
