# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate tracked state entering word 9 on the 604l exact and wrong pair."""
from pathlib import Path
import sys

import numpy as np
from state604o import EXPECTED, MARK, TRACE, bits, build, change, instrument, run, target
from transfer604p import SET


def observer(d,bank=None):
    instrument(d)
    f = d/'m110d/appd_walsh.h'
    s = f.read_text()
    if bank is not None:
        value = ','.join('{'+','.join(float(x).hex() for x in v)+'}' for v in bank)
        s = change(s,TRACE,change(SET,'BANK604',value)+TRACE)
    s = s.replace('in.start_sym+11*1280','in.start_sym+9*1280')
    f.write_text(change(s,'in.start_sym+12*1280','in.start_sym+10*1280'))


def observe(result,want):
    digest,trial,log = result
    assert trial[1]==want and 'Window604 54911 60031' in log
    a = trial[2][0]
    words = [s.split() for s in log if s.startswith('W604 ')]
    assert len(words)==a[4]==12 and not a[5]
    def stream(k):
        return ''.join(w[k][-6:]+w[k][:-6] for w in words)
    first,second = stream(4),stream(5)
    assert second.find(MARK)==a[3] and bool(a[2])==(a[3]>=0)
    assert bits(a[-1])[:432]==second[:432]
    def errors(x):
        return np.flatnonzero([i!=j for i,j in zip(x[:432],bits(want),strict=True)])
    def table(key,shape):
        z = np.array([[float.fromhex(x) for x in l.split()[1:]]
                      for l in log if l.startswith(key+' ')])
        assert z.shape==shape and np.isfinite(z).all()
        return z
    bad = errors(second)
    print('first',len(errors(first)),'refined',len(bad),'same17',bad.tolist()==EXPECTED,
          'first/refined EOM',first.find(MARK),a[3],'q',words[9][2],flush=True)
    return dict(state=table('State604',(12,49)),grid=table('Grid604',(1280,2)),
                soft=table('Soft604',(80,2)),end=a[3],bad=bad,first=errors(first))


def capture(root,d):
    order,t,want = target(root)
    d.mkdir(mode=0o700)
    build(d/'base',instrument=observer)
    bank,controls = [],{}
    for m in (6,7):
        wave = d/f'wave{m}'
        native = run(t,order+10*m,wave,exe=d/'base/probe')
        assert native[:2]==run(t,order,wave,True)[:2]
        print('control',m,end=' ')
        z = observe(native,want)
        assert not len(z['first']) and z['end']==432 and z['bad'].tolist()==([] if m==6 else EXPECTED)
        np.savez(d/f'{m}.npz',**z)
        bank.append(z['state'][9])
        controls[m] = native[:2]
    build(d/'trial',instrument=lambda path: observer(path,bank))
    for m in (6,7):
        with np.load(d/f'{m}.npz') as ref:
            for family in (0,7,3,4):
                donor = 13-m if family else m
                key = (donor-6)*8+(family or 7)
                result = run(t,order+10*key,d/f'wave{m}',True,exe=d/'trial/probe')
                assert result[0]==controls[m][0] and result[1][2][1]==controls[m][1][2][1]
                print(m,family,end=' ')
                z = observe(result,want)
                np.testing.assert_array_equal(z['grid'],ref['grid'])
                expected = ref['state'][:10].copy()
                for flag,idx in [(1,0),(2,slice(1,4)),(4,slice(4,None))]:
                    if family&flag:
                        expected[9,idx] = bank[donor-6][idx]
                np.testing.assert_array_equal(z['state'][:10],expected)
                if not family:
                    assert result[:2]==controls[m]
                    for k in z:
                        np.testing.assert_array_equal(z[k],ref[k])
                np.savez(d/f'{m}-{family}.npz',**z)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    capture(*map(Path,sys.argv[1:]))
