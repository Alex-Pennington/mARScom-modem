# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare the coherent list with native reach without changing any selection."""
from coverage604ae import Path,sys,cases,replay,pack,kit,build,EXPECTED

TARGETS = {'control2':[0],'low-29126412':[3],'low-29126415':[0,4],
           'low-29126416':[2],'low-29126417':[0]}


def observe(f):
    k = '        // Deep fades can leave a valid Short block boundary'
    kit.replace(f,k,r'''
        if(ip->input_bits==40){
            std::fprintf(stderr,"Coherent %d",int(flat604));
            walsh_visit_paths(s1,s2,code,[&](const auto &bits){
                unsigned long long w=0;
                for(int i=0;i<40;++i)w|=uint64_t(bits[i])<<i;
                std::fprintf(stderr," %llu",w);
            });
            std::fputc('\n',stderr);
        }
'''+k)


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'coherent',observe)
    for name,blocks in TARGETS.items():
        row = list(dict(cases())[name])
        if name=='control2':
            row[4] = 1
        for level in (-3,8):
            row[1] = level
            base,_ = replay(d,d/'baseline',row)
            actual,log = replay(d,d/'coherent',row)
            assert base==actual
            _,truth,(a,b) = actual
            assert a==b and a[:4]==(1,1,1,len(truth)*4)
            n = 15 if name=='control2' else EXPECTED[name]
            assert (int(truth,16)^int(a[-1],16)).bit_count()==(n if level==-3 else 0)
            for i in (0,1):
                lists = [line.split()[2:] for line in log if line.startswith(f'Coherent {i} ')]
                assert len(lists)==a[4]
                for j in blocks:
                    ref = pack(truth,j)
                    pool = list(map(int,lists[j]))
                    assert len(pool)==len(set(pool))==1536
                    hits = [k%24+1 for k,v in enumerate(pool) if v==ref]
                    print(name,level,i,j,min((x^ref).bit_count() for x in pool),hits,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
