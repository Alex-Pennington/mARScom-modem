# SPDX-License-Identifier: GPL-3.0-or-later
"""Substitute only word 9 carrier compensation before coherent rescoring."""
from pathlib import Path
import sys

import numpy as np
from persist604x import patch, trace
from word604q import build, change, run, target


def rotation(src,wr):
    patch(src,np.zeros((2,49)))
    f = src/'m110d/appd_walsh.h'
    s = change(f.read_text(),'if(!use_predict && pos==in.start_sym+8*1280 && !i){',
               'if(false){')
    data = ','.join(float(x).hex() for x in wr.flatten())
    key = '            const cplx compensate = std::polar(1.0, -carrier_phase);'
    f.write_text(change(s,key,'''
            double phase604 = carrier_phase;
            if(!use_predict && pos==in.start_sym+9*1280){
                static const double w604[2][40]={'''+data+'''};
                phase604=0;
                for(int j=1;j<=i;j++)
                    phase604=std::remainder(phase604+w604[mask604][j]*kWalshLen,2*M_PI);
                std::fprintf(stderr,"Rotation604 %a %a\\n",carrier_phase,phase604);
            }
            const cplx compensate = std::polar(1.0, -phase604);
'''))


def check(root,base,prev,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    wr = np.stack([np.load(prev/f'{m}-{m}.npz')['loop'][1,:,4] for m in (6,7)])
    build(d/'src',instrument=lambda src:rotation(src,wr))
    phases = {}
    for m in (6,7):
        wave = base/f'wave{m}'
        native = run(t,order,wave,True)[:2]
        with np.load(prev/f'{m}-{m}.npz') as ref:
            for donor in (m,13-m):
                result = run(t,order+10*(donor-6),wave,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,donor,end=' ')
                z = trace(result,want)
                phases[m,donor] = np.array([[float.fromhex(x) for x in l.split()[1:]]
                                           for l in result[2] if l.startswith('Rotation604 ')])
                assert phases[m,donor].shape==(40,2)
                for k in ('state','grid','first','loop'):
                    np.testing.assert_array_equal(z[k],ref[k])
                np.testing.assert_array_equal(z['soft'][:,0],ref['soft'][:,0])
                if donor==m:
                    assert result[:2]==native
                    for k in ref.files:
                        np.testing.assert_array_equal(z[k],ref[k])
                print('refined sign changes',np.count_nonzero(
                    np.sign(z['soft'][:,1])!=np.sign(ref['soft'][:,1])))
                np.savez(d/f'{m}-{donor}.npz',**z,phases=phases[m,donor])
    for (m,n),v in phases.items():
        np.testing.assert_array_equal(v[:,0],phases[m,m][:,0])
        np.testing.assert_array_equal(v[:,1],phases[n,n][:,0])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
