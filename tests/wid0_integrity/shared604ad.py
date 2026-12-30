# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace common wrong outputs, counting only payload bits at each stage."""
from fragment604ac import Path,sys,cases,replay,pack,kit,build

EXPECTED = {'low-29126412':24,'low-29126415':50,'low-29126416':16,
            'low-29126417':21,'control2':24}


def word(data,j):
    part = data[10*j:10*(j+1)]
    return pack(part.ljust(10,'0'),0),pack(('f'*len(part)).ljust(10,'0'),0)


def trace(truth,arm,i,log):
    rows = [x.split()[2:] for x in log if x.startswith(f'Trace {i} ')]
    q = [x.split()[2:] for x in log if x.startswith(f'Quality {i} ')]
    assert len(q)==len(rows)==arm[4] and len(rows)*10>=len(truth)+8
    total = 0
    for j,(pos,stop,*words) in enumerate(rows):
        assert pos==q[j][0] and stop=='0'
        values = list(map(int,words))
        expected,valid = word(arm[-1]+'4b65a5b2',j)
        assert values[-1]&valid==expected
        ref,mask = word(truth,j)
        errors = [((v^ref)&mask).bit_count() for v in values]
        total += errors[-1]
        if any(errors):
            print(i,j,pos,round(float(q[j][1]),6),q[j][2],errors,flush=True)
    return total


def report(d,targets=EXPECTED):
    if not (d/'baseline').exists() or not (d/'trace').exists():
        kit.build(d/'baseline')
        build(d/'trace')
    for name,n in targets.items():
        row = dict(cases())[name]
        control,_ = replay(d,d/'baseline',row)
        actual,log = replay(d,d/'trace',row)
        assert control==actual
        _,truth,pair = actual
        a,b = pair
        assert a==b and a[:4]==(1,1,1,len(truth)*4) and len(a[-1])==len(truth)
        assert (int(a[-1],16)^int(truth,16)).bit_count()==n
        print(name,a[3:5],n,flush=True)
        for i,arm in enumerate(pair):
            assert trace(truth,arm,i,log)==n


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
