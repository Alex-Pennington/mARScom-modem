# SPDX-License-Identifier: GPL-3.0-or-later
"""Reciprocal intervention on saved word-11 state, stock arm only. No selector."""
from pathlib import Path
import sys

import numpy as np
from state604o import TRACE, build, change, instrument, parse, run, target

SET = r'''
            if(!use_predict && pos==in.start_sym+11*1280 && !i){
                static const double bank[2][49]={BANK604};
                const double *v=bank[mask604>>3];
                if(mask604&1) tau=v[0];
                if(mask604&2){ wr=v[1]; h=cplx(v[2],v[3]); }
                if(mask604&4) for(int o=0;o<NF;o++){
                    g[o]=cplx(v[4+3*o],v[5+3*o]);
                    pw[o]=v[6+3*o];
                }
            }
'''


def transfer(root,base,out):
    order,t,truth = target(root)
    obs = {}
    for m in (3,7):
        with np.load(base/f'{m}.npz') as z:
            obs[m] = dict(z)
    def emit(d):
        instrument(d)
        f = d/'m110d/appd_walsh.h'
        bank = ','.join('{'+','.join(float(v).hex() for v in obs[m]['state'][11])+'}'
                        for m in (3,7))
        f.write_text(change(f.read_text(),TRACE,change(SET,'BANK604',bank)+TRACE))
    out.mkdir(mode=0o700)
    build(out/'src',instrument=emit)
    for m in (3,7):
        path = base/f'wave{m}'
        ref = obs[m]
        for family in (0,7,1,2,4,6,5,3):
            donor = 10-m if family else m
            key = int(donor==7)*8+(family or 7)
            digest,trial,log = run(t,order+10*key,path,True,exe=out/'src/probe')
            assert trial[1]==truth
            print('input',m,'exchange',family,end=' ')
            z = parse(log,trial)
            np.testing.assert_array_equal(z['grid'],ref['grid'])
            expected = ref['state'].copy()
            for flag,idx in [(1,0),(2,slice(1,4)),(4,slice(4,None))]:
                if family&flag:
                    expected[11,idx] = obs[donor]['state'][11,idx]
            np.testing.assert_array_equal(z['state'],expected)
            if family==0:
                np.testing.assert_array_equal(z['soft'],ref['soft'])
                native = trial
                wave_hash = digest
                assert trial[2][0][3]==(-1 if m==3 else 432)
            assert digest==wave_hash and trial[2][1]==native[2][1]
            np.savez(out/f'{m}-{family}.npz',soft=z['soft'],end=trial[2][0][3])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    transfer(*map(Path,sys.argv[1:]))
