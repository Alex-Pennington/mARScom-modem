# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare 604s interventions with identical grids but mask 6 entry state."""
import os
from pathlib import Path
import sys

import numpy as np
from sustained604s import COORD, observe, run, target
from state604o import MARK


def check(root,base,prev,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    env = 'SINDRI_COORD604'
    assert env not in os.environ
    with np.load(base/'6.npz') as ref:
        fixed = ref['state'][9]
    for m in (6,7):
        path = base/f'wave{m}'
        native = run(t,order,path,True)[:2]
        here,other = COORD[m],COORD[13-m]
        with np.load(base/('6.npz' if m==6 else '7-7.npz')) as anchor:
            np.testing.assert_array_equal(anchor['state'][9],fixed)
            assert not anchor['bad'].size and not anchor['first'].size and anchor['end']==432
        for label,coords in [('all',other),('time',other[:4]+here[4:]),('freq',here[:4]+other[4:])]:
            os.environ[env] = ' '.join(x.hex() for x in coords)
            try:
                result = run(t,order+70,path,True,exe=prev/'src/probe')
            finally:
                os.environ.pop(env,None)
            assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
            line, = [l.split() for l in result[2] if l.startswith('Coord604 ')]
            assert line[-1]=='576' and (float(line[1]),*map(float.fromhex,line[2:6]))==here
            print(m,label,end=' ')
            z = observe(result,want)
            words = [l.split()[4] for l in result[2] if l.startswith('W604 ')]
            marker = ''.join(w[-6:]+w[:-6] for w in words).find(MARK)
            np.testing.assert_array_equal(z['state'][9],fixed)
            name = f'{m}-{label}.npz'
            with np.load(prev/name) as ctrl:
                np.testing.assert_array_equal(z['grid'],ctrl['grid'])
                np.testing.assert_array_equal(z['state'][:9],ctrl['state'][:9])
                print('sign changes',np.sum(np.sign(z['soft'])!=np.sign(ctrl['soft']),axis=0),
                      'exact',marker==z['end']==432 and not z['bad'].size and not z['first'].size)
            np.savez(d/name,**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
