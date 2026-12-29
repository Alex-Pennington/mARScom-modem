# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross only the endpoint slope or the residual in word 9 phase compensation."""
from pathlib import Path
import sys

import numpy as np
from persist604x import trace
from word604q import build, change, run, target
from rotation604z import rotation


def plans(phases):
    raw = np.unwrap(phases,axis=1)
    assert raw.shape==(2,40) and not raw[:,0].any()
    trend = raw[:,39,None]*np.arange(40)/39
    residual = raw-trend
    x = np.stack([trend[::-1]+residual,trend+residual[::-1],np.zeros_like(raw)])
    np.testing.assert_allclose(x[0]+x[1],raw+raw[::-1],rtol=0,atol=1e-13)
    return x.reshape(6,40)


def patch(src,angles):
    rotation(src,np.zeros((2,40)))
    f = src/'m110d/appd_walsh.h'
    data = ','.join(float(x).hex() for x in angles.flat)
    s = f.read_text()
    start = s.index('                static const double w604')
    stop = s.index('                std::fprintf(stderr,"Rotation604',start)
    f.write_text(change(s,s[start:stop],'''
                static const double angles[6][40]={'''+data+'''};
                phase604=angles[mask604][i];
'''))


def check(root,base,prev,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    phases = np.stack([np.load(prev/f'{m}-{m}.npz')['phases'][:,0] for m in (6,7)])
    angles = plans(phases)
    build(d/'src',instrument=lambda src:patch(src,angles))
    for m in (6,7):
        wave = base/f'wave{m}'
        native = run(t,order,wave,True)[:2]
        with np.load(prev/f'{m}-{m}.npz') as ref:
            for j,label in enumerate(('trend','residual','zero')):
                key = 2*j+m-6
                result = run(t,order+10*key,wave,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,label,end=' ')
                z = trace(result,want)
                rotations = np.array([[float.fromhex(v) for v in l.split()[1:]]
                                      for l in result[2] if l.startswith('Rotation604 ')])
                np.testing.assert_array_equal(rotations[:,0],phases[m-6])
                np.testing.assert_array_equal(rotations[:,1],angles[key])
                for k in ('state','grid','first','loop'):
                    np.testing.assert_array_equal(z[k],ref[k])
                np.testing.assert_array_equal(z['soft'][:,0],ref['soft'][:,0])
                print('distance from self',len(set(z['bad'])^set(ref['bad'])))
                np.savez(d/f'{m}-{label}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
