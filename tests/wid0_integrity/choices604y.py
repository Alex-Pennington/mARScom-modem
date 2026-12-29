# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate tracking feedback from current-symbol scoring on 604x self traces."""
from pathlib import Path
import sys

import numpy as np
from persist604x import patch, trace
from word604q import build, change, run, target


def hook(src,loops):
    patch(src,np.zeros((2,49)))
    f = src/'m110d/appd_walsh.h'
    s = change(f.read_text(),'if(!use_predict && pos==in.start_sym+8*1280 && !i){',
               'if(false){')
    data = ','.join(str(int(x)) for x in loops.flatten())
    key = '            cplx meas = acc[dn] / (double)kWalshLen;'
    f.write_text(change(s,key,'''
            if(!use_predict && pos==in.start_sym+9*1280){
                static const int choices[2][40][2]={'''+data+'''};
                auto v = choices[mask604>>3][i];
                if(mask604&1) dn=v[0];
                if(mask604&2) dh=v[1];
            }
'''+key))


def check(root,base,prev,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    loops = np.stack([np.load(prev/f'{m}-{m}.npz')['loop'][1,:,1:3] for m in (6,7)])
    assert np.isin(loops,[0,1,2,3]).all()
    build(d/'src',instrument=lambda src:hook(src,loops))
    for m in (6,7):
        wave = base/f'wave{m}'
        native = run(t,order,wave,True)[:2]
        with np.load(prev/f'{m}-{m}.npz') as ref:
            for family in (0,1,2,3):
                donor = 13-m if family else m
                key = 8*(donor-6)+(family or 3)
                result = run(t,order+10*key,wave,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,family,'blocks',result[1][2][0][4],end=' ')
                z = trace(result,want)
                np.testing.assert_array_equal(z['state'][:10],ref['state'][:10])
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                for flag,j in [(1,1),(2,2)]:
                    if (family or 3)&flag:
                        np.testing.assert_array_equal(z['loop'][1,:,j],loops[donor-6,:,j-1])
                if not family:
                    assert result[:2]==native
                    for k in ref.files:
                        np.testing.assert_array_equal(z[k],ref[k])
                print('errors',np.bincount(z['bad']//40),'vs self',len(set(z['bad'])^set(ref['bad'])))
                np.savez(d/f'{m}-{family}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
