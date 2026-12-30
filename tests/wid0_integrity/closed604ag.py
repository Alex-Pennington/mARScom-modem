# SPDX-License-Identifier: GPL-3.0-or-later
"""Closed first-pass control and actual recovery reach on the delay variant."""
from coverage604ae import Path,sys,cases,replay,pack,kit,build,EXPECTED,observe,check
from shared604ad import word


def instrument(f):
    observe(f)
    k = '        // Use the first codeword as training for the second pass.'
    kit.replace(f,k,r'''
        if(ip->input_bits==40){
            auto closed=walsh_closed_path(s1,s2,code);
            unsigned long long w=0;
            for(int i=0;i<40;++i)w|=uint64_t(closed[i])<<i;
            std::fprintf(stderr,"Closed %d %ld %llu\n",int(flat604),pos-nsym*kWalshLen,w);
        }
'''+k)


def examine(truth,arm,i,log):
    check(truth,arm,i,log)
    def values(name):
        return [list(map(int,l.split()[2:])) for l in log if l.startswith(f'{name} {i} ')]
    total = 0
    for j,(a,b) in enumerate(zip(values('Trace'),values('Closed'),strict=True)):
        pos,stop,v,mid,out = a
        ref,mask = word(truth,j)
        assert pos==b[0] and not stop
        assert out&mask==word(arm[-1],j)[0]
        errors = [((x^ref)&mask).bit_count() for x in (v,b[1],mid,out)]
        total += errors[-1]
        if any(errors):
            print('stages',i,j,errors,flush=True)
    assert total==(int(arm[-1],16)^int(truth,16)).bit_count()


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'closed',instrument)
    for name,n in [('control2',15),*list(EXPECTED.items())[:-1]]:
        for level in (-3,8):
            row = list(dict(cases())[name])
            if name=='control2':
                row[4] = 1
            row[1] = level
            base,_ = replay(d,d/'baseline',row)
            actual,log = replay(d,d/'closed',row)
            assert base==actual
            _,truth,(a,b) = actual
            assert a==b and a[:4]==(1,1,1,len(truth)*4)
            assert (int(a[-1],16)^int(truth,16)).bit_count()==(n if level==-3 else 0)
            print(name,level,len(truth)*4,flush=True)
            for i,arm in enumerate((a,b)):
                examine(truth,arm,i,log)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
