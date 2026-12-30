# SPDX-License-Identifier: GPL-3.0-or-later
"""Conditional byte ranking after the receiver decision. No forced output."""
import math
from marker603ak import (build,trace,change,Path,sys,TemporaryDirectory,targets,
                         run,pack)


def instrument(s):
    k = '                    if(take)return alt;'
    return change(trace(s),k,r'''
                    for(unsigned x=0;x<256;++x){
                        uint64_t raw=(uint64_t(x)<<32)|0x4b65a5b2ULL, w=0;
                        for(int i=0;i<40;++i)
                            w|=((raw>>(39-i))&1ULL)<<((i+34)%40);
                        double f=score(w), p=predict(w,0);
                        std::fprintf(stderr,"Conditional %u %llu %a %a\n",
                            x,(unsigned long long)w,f,p);
                    }
'''+k)


def rank(scores,truth):
    assert len(scores)==256 and all(map(math.isfinite,scores))
    other = [s for i,s in enumerate(scores) if i!=truth]
    return (sum(s>scores[truth] for s in other),other.count(scores[truth]),
            round(scores[truth]-max(other),9))


def report(root,d,original):
    build(d,instrument)
    seen = set()
    for t,truth,pair in targets(root):
        seed = t[0]
        seen.add(seed)
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            _,before,_ = run(args,1,Path(tmp)/'control',exe=original)
            _,after,log = run(args,1,Path(tmp)/'audit',exe=d/'probe')
        assert before==after and after[1]==truth
        rows = [l.split()[1:] for l in log if l.startswith('Conditional ')]
        assert len(rows)==256
        for x,(i,w,f,p) in enumerate(rows):
            assert x==int(i) and int(w)==pack(f'{x:02x}4b65a5b2',0)
        target = int(truth[-2:],16)
        for j,name in [(2,'fit'),(3,'prediction')]:
            print(seed,name,rank([float.fromhex(row[j]) for row in rows],target))
    assert seen=={4804461,4808248}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
