# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross sampling coordinates on word 9 while holding tracking at mask 7."""
import os
from pathlib import Path
import sys

import numpy as np
from word604q import build, change, observe, observer, run, target

HOOK = r'''
            if(!use_predict){
                std::fprintf(stderr,"Coord604 %ld %a %a %a %a %ld\n",
                    t0_,t0f_,phase_offset_,rate_,fo_,long(data_start_sym_));
                if(auto value=std::getenv("SINDRI_COORD604")){
                    if(std::sscanf(value,"%la %la %la %la %la",
                        &alt604[0],&alt604[1],&alt604[2],&alt604[3],&alt604[4])!=5) std::abort();
                    swap604=true;
                }
            }
'''


def patch(d,bank):
    observer(d,bank)
    f = d/'bench.cpp'
    s = change(f.read_text(),'inline bool use_predict;', '''inline bool use_predict;
inline bool word604=false, swap604=false;
inline double alt604[5]{};''')
    f.write_text(s)
    f = d/'m110d/appd_walsh.h'
    key = '        const double recovery_timing = tau;'
    s = change(f.read_text(),key,'''        word604=swap604 && !use_predict && pos==in.start_sym+9*1280;
'''+key)
    key = '        pos += (long)nsym * kWalshLen;'
    f.write_text(change(s,key,'        word604=false;\n'+key))
    f = d/'m110d/appd_rx.h'
    key = '            decode_walsh({[this]'
    s = change(f.read_text(),key,HOOK+key)
    key = '        if (fo_ == 0) return v;'
    s = change(s,key,'''        if(word604){
            if(alt604[4]==0) return v;
            return v * std::polar(1.0, -2 * M_PI * alt604[4] * n / fs_);
        }
'''+key)
    key = 'return at(spos(sym_pos, tau + phase_offset_));'
    f.write_text(change(s,key,'''if(word604)
        return at(alt604[0]+alt604[1]+sym_pos*sps_*alt604[3]+(tau+alt604[2]));
        '''+key))


def check(root,base,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    bank = [np.load(base/f'{m}.npz')['state'][9] for m in (6,7)]
    build(d/'src',instrument=lambda src:patch(src,bank))
    coords,controls = {},{}
    env = 'SINDRI_COORD604'
    assert env not in os.environ
    def probe(m,coord=None):
        if coord is not None:
            os.environ[env] = ' '.join(x.hex() for x in coord)
        try:
            result = run(t,order+150,base/f'wave{m}',True,exe=d/'src/probe')
        finally:
            os.environ.pop(env,None)
        z = observe(result,want)
        line, = [l for l in result[2] if l.startswith('Coord604 ')]
        coord0 = tuple(float.fromhex(s) for s in line.split()[2:6])
        origin = (float(line.split()[1]),*coord0)
        np.testing.assert_array_equal(z['state'][9],bank[1])
        if m in controls:
            assert result[0]==controls[m][0] and result[1][2][1]==controls[m][1][2][1]
            assert coords[m]==origin and line.split()[-1]==controls[m][2]
        else:
            controls[m] = result[0],result[1],line.split()[-1]
            coords[m] = origin
            print('native coordinates',m,origin,controls[m][2])
        return z
    for m in (6,7):
        z = probe(m)
        with np.load(base/('6-7.npz' if m==6 else '7.npz')) as ref:
            for k in z:
                np.testing.assert_array_equal(z[k],ref[k])
    assert controls[6][2]==controls[7][2]
    for m in (6,7):
        for donor in (m,13-m):
            print('audio',m,'coord',donor,end=' ')
            z = probe(m,coords[donor])
            with np.load(base/('6-7.npz' if donor==6 else '7.npz')) as ref:
                if m==donor:
                    for k in z:
                        np.testing.assert_array_equal(z[k],ref[k])
                diff = np.flatnonzero(np.any(z['grid']!=ref['grid'],axis=1))
                print('equal tail starts',diff[-1]+1 if len(diff) else 0,
                      'soft signs',np.sum(np.sign(z['soft'])!=np.sign(ref['soft']),axis=0),
                      'donor errors',np.array_equal(z['bad'],ref['bad']))
            np.savez(d/f'{m}-{donor}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
