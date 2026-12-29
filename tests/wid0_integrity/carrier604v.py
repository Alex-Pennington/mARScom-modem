# SPDX-License-Identifier: GPL-3.0-or-later
"""Exchange angular frequency or complex gain at word 9 on 604q audio."""
from pathlib import Path
import sys

import numpy as np
from word604q import MARK, build, change, observe, observer, run, target


def split(src,bank):
    observer(src,bank)
    f = src/'m110d/appd_walsh.h'
    s = change(f.read_text(),'if(mask604&1) tau=v[0];','if(mask604&1) wr=v[1];')
    f.write_text(change(s,'if(mask604&2){ wr=v[1]; h=cplx(v[2],v[3]); }',
                        'if(mask604&2) h=cplx(v[2],v[3]);'))


def check(root,base,prior,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    bank = [np.load(base/f'{m}.npz')['state'][9] for m in (6,7)]
    build(d/'src',instrument=lambda src:split(src,bank))
    for m in (6,7):
        donor = 13-m
        path = base/f'wave{m}'
        native = run(t,order,path,True)[:2]
        with np.load(base/f'{m}.npz') as ref,np.load(prior/f'{m}-2.npz') as joint:
            for flag,label,idx in ((1,'wr',1),(2,'gain',slice(2,4))):
                key = (donor-6)*8+flag
                result = run(t,order+10*key,path,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,label,end=' ')
                z = observe(result,want)
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                expected = ref['state'][:10].copy()
                expected[9,idx] = bank[donor-6][idx]
                np.testing.assert_array_equal(z['state'][:10],expected)
                words = [l.split()[4] for l in result[2] if l.startswith('W604 ')]
                assert ''.join(w[-6:]+w[:-6] for w in words).find(MARK)==432
                assert not z['first'].size
                print('difference versus joint',len(set(z['bad'])^set(joint['bad'])))
                np.savez(d/f'{m}-{label}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
