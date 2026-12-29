# SPDX-License-Identifier: GPL-3.0-or-later
"""Maintain the word-9 coordinate swap through EOM, fixed incoming state."""
import os
from pathlib import Path
import sys

import numpy as np
from coords604r import build, change, observe, patch, run, target

# Recheck both pre-intervention acquisitions against 604r before interpretation.
COORD = {6:(6539.,.35740011079269607,0.,1.000098485285086,-74.8867086940224),
         7:(6539.,.26336698383693147,0.,1.0001299372924308,-74.87602767761051)}


def sustained(d,bank):
    patch(d,bank)
    f = d/'m110d/appd_walsh.h'
    s = change(f.read_text(),'word604=swap604 && !use_predict && pos==',
               'word604=swap604 && !use_predict && pos>=')
    f.write_text(s)


def check(root,base,prev,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    bank = [np.load(base/f'{m}.npz')['state'][9] for m in (6,7)]
    build(d/'src',instrument=lambda src:sustained(src,bank))
    env = 'SINDRI_COORD604'
    assert env not in os.environ
    for m in (6,7):
        donor = 13-m
        here,other = COORD[m],COORD[donor]
        with np.load(prev/f'{donor}-{donor}.npz') as ref:
            expected = ref['bad']
        path = base/f'wave{m}'
        native = run(t,order,path,True)[:2]
        for label,coords in [('all',other),('time',other[:4]+here[4:]),('freq',here[:4]+other[4:])]:
            os.environ[env] = ' '.join(x.hex() for x in coords)
            try:
                result = run(t,order+150,path,True,exe=d/'src/probe')
            finally:
                os.environ.pop(env,None)
            assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
            line, = [l.split() for l in result[2] if l.startswith('Coord604 ')]
            assert line[-1]=='576' and (float(line[1]),*map(float.fromhex,line[2:6]))==here
            print(m,label,end=' ')
            z = observe(result,want)
            np.testing.assert_array_equal(z['state'][9],bank[1])
            if label=='all':
                with np.load(prev/f'{m}-{donor}.npz') as ctrl:
                    for k in ('grid','soft'):
                        np.testing.assert_array_equal(z[k],ctrl[k])
                    np.testing.assert_array_equal(z['state'][:11],ctrl['state'][:11])
            print('by word',np.bincount(z['bad']//40,minlength=11),
                  'matches donor',np.array_equal(z['bad'],expected),flush=True)
            np.savez(d/f'{m}-{label}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
