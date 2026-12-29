# SPDX-License-Identifier: GPL-3.0-or-later
"""Move the reciprocal 604u carrier intervention to the preceding word."""
from pathlib import Path
import sys

import numpy as np
from word604q import MARK, bits, build, change, observe, observer, run, target


def patch(src,bank):
    observer(src,bank)
    f = src/'m110d/appd_walsh.h'
    s = change(f.read_text(),'pos==in.start_sym+9*1280 && !i',
               'pos==in.start_sym+8*1280 && !i')
    key = '            wr += kPllB * pe / kWalshLen;'
    f.write_text(change(s,key,r'''
            if(!use_predict && (pos==in.start_sym+8*1280 || pos==in.start_sym+9*1280))
                std::fprintf(stderr,"Loop604 %d %d %d %a %a %a %a %a\n",
                    i,dn,dh,tau,wr,h.real(),h.imag(),pe);
'''+key))


def trace(result,want):
    a = result[1][2][0]
    words = [l.split() for l in result[2] if l.startswith('W604 ')]
    def stream(k):
        return ''.join(w[k][-6:]+w[k][:-6] for w in words)
    if a[4]==12:
        z = observe(result,want)
    else:
        # Trace precedes the weak-block break. Exclude its uncommitted bits.
        assert result[1][1]==want and a[2:6]==[0,-1,10,0] and len(words)==11
        assert words[10][1]=='1' and words[10][4]!=words[10][5]
        assert bits(a[-1])==stream(5)[:400]
        def bad(k):
            return np.flatnonzero([x!=y for x,y in zip(stream(k)[:400],bits(want)[:400],strict=True)])
        def table(name,shape):
            arr = np.array([[float.fromhex(x) for x in l.split()[1:]]
                            for l in result[2] if l.startswith(name+' ')])
            assert arr.shape==shape and np.isfinite(arr).all()
            return arr
        z = dict(state=table('State604',(11,49)),grid=table('Grid604',(1280,2)),
                 soft=table('Soft604',(80,2)),end=-1,bad=bad(5),first=bad(4))
        print('weak abort at 10',words[10][2])
    print('first errors by word',np.bincount(z['first']//40),'first marker',stream(4).find(MARK))
    rows = np.array([[int(v) if i<3 else float.fromhex(v) for i,v in enumerate(l.split()[1:])]
                     for l in result[2] if l.startswith('Loop604 ')])
    # Decimal symbol numbers are printed separately from hexadecimal floats.
    assert rows.shape==(80,8) and np.isfinite(rows).all()
    z['loop'] = rows.reshape(2,40,8)
    np.testing.assert_array_equal(z['loop'][:,:,0],np.tile(np.arange(40),(2,1)))
    np.testing.assert_array_equal(z['loop'][:,0,3:7],z['state'][8:10,:4])
    return z


def check(root,base,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    bank = [np.load(base/f'{m}.npz')['state'][8] for m in (6,7)]
    build(d/'src',instrument=lambda src:patch(src,bank))
    for m in (6,7):
        wave = base/f'wave{m}'
        native = run(t,order,wave,True)[:2]
        with np.load(base/f'{m}.npz') as ref:
            for donor in (m,13-m):
                key = 8*(donor-6)+2
                result = run(t,order+10*key,wave,True,exe=d/'src/probe')
                assert result[0]==native[0] and result[1][2][1]==native[1][2][1]
                print(m,donor,end=' ')
                z = trace(result,want)
                expected = ref['state'][:9].copy()
                expected[8,1:4] = bank[donor-6][1:4]
                np.testing.assert_array_equal(z['state'][:9],expected)
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                if m==donor:
                    assert result[:2]==native
                    for k in ref.files:
                        np.testing.assert_array_equal(z[k],ref[k])
                    anchor = z['loop']
                else:
                    for j,label in [(1,'carrier'),(2,'combined')]:
                        ix = np.flatnonzero(z['loop'][1,:,j]!=anchor[1,:,j])
                        print(label,len(ix),ix[:3])
                _,wr,x,y = z['state'][9,:4]
                print('wr phase',wr,np.angle(complex(x,y)),'errors',np.bincount(z['bad']//40))
                np.savez(d/f'{m}-{donor}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
