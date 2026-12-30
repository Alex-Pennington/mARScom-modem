# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure coherent list coverage offline without widening the decoder."""
import numpy as np
from missing520 import count
from coherent604ah import Path,sys,cases,replay,pack,kit,build,EXPECTED,observe,TARGETS


def instrument(f):
    observe(f)
    k = '            std::fprintf(stderr,"Coherent %d",int(flat604));'
    kit.replace(f,k,r'''
            std::fprintf(stderr,"Soft %d %d",int(flat604),int(ip->increment));
            for(double x:rescored) std::fprintf(stderr," %a",x);
            std::fputc('\n',stderr);
'''+k)


def inspect(log,i,j,ref,n):
    def rows(tag):
        data = [line.split()[2:] for line in log if line.startswith(f'{tag} {i} ')]
        assert len(data)==n
        return data[j]
    inc,*raw = rows('Soft')
    assert int(inc)==11 and len(raw)==80
    soft = np.array(list(map(float.fromhex,raw)))
    pool = list(map(int,rows('Coherent')))
    assert len(pool)==len(set(pool))==1536
    bits = (ref>>np.arange(40))&1
    rank = count(bits,soft)
    assert (ref in pool)==(rank<=24)
    if ref in pool:
        assert pool.index(ref)%24+1==rank
    return rank


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'ranks',instrument)
    for name,blocks in TARGETS.items():
        if name=='control2':
            continue
        row = list(dict(cases())[name])
        for level in (-3,8):
            row[1] = level
            base,_ = replay(d,d/'baseline',row)
            actual,log = replay(d,d/'ranks',row)
            assert base==actual
            _,truth,(a,b) = actual
            assert a==b and a[:4]==(1,1,1,len(truth)*4)
            assert (int(truth,16)^int(a[-1],16)).bit_count()==(EXPECTED[name] if level==-3 else 0)
            for j in blocks:
                ref = pack(truth,j)
                ranks = [inspect(log,i,j,ref,a[4]) for i in range(2)]
                if level==8:
                    assert ranks==[1,1]
                print(name,level,j,ranks,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
