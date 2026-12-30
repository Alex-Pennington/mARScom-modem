# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe final payload and marker without supplying either to the receiver."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from prefix603ai import targets
from restrict603af import build,change,run,restrict
from truth603q import pack


def trace(s):
    s = restrict(s)
    k = '        if(trial603 && ip->input_bits==40 && !weak_block'
    s = change(s,k,'        auto mid603 = refined;\n'+k)
    k = '                    double fit=score(word)-best.first;'
    s = change(s,k,r'''
                    std::fprintf(stderr,"Proposal %ld %llu %llu\n",block,
                        (unsigned long long)best.second,(unsigned long long)word);
'''+k)
    k = '        if (weak_block && v != refined) break;'
    return change(s,k,r'''
        if(ip->input_bits==40){
            std::fprintf(stderr,"Stage %d %ld %.10g %d",
                trial603?2:int(use_predict),pos-nsym*kWalshLen,bq,alt_wins);
            for(auto w:{v,mid603,train603(v),train603(mid603),refined}){
                unsigned long long bits=0;
                for(int i=0;i<40;++i)bits|=uint64_t(w[i])<<i;
                std::fprintf(stderr," %llu",bits);
            }
            std::fputc('\n',stderr);
        }
'''+k)


def errors(word,ref):
    delta = word ^ ref
    # Six-bit cyclic offset in the closed path. First octet is payload.
    mask = pack('ff00000000',0)
    return (delta & mask).bit_count(), (delta & ~mask).bit_count()


def report(root,d):
    build(d,trace)
    seen = set()
    for t,truth,pair in targets(root):
        seed = t[0]
        seen.add(seed)
        with TemporaryDirectory() as tmp:
            _,(_,ref,arms),log = run(t[:-1]+['012'],1,Path(tmp)/'wave',exe=d/'probe')
        assert truth==ref and arms[:2]==pair
        block = len(truth)//10
        assert len(truth)%10==2
        expected = pack(truth+'4b65a5b2',block)
        outs = []
        for k,a in enumerate(arms):
            rows = [l.split()[2:] for l in log if l.startswith(f'Stage {k} ')]
            assert len(rows)==block+1==a[4]
            data = a[-1]
            if a[2]:
                assert data==truth and a[3]==len(truth)*4
                data += '4b65a5b2'
            assert len(data)==10*len(rows)
            for i,row in enumerate(rows):
                assert int(row[-1])==pack(data,i)
                if i<block:
                    assert int(row[-1])==pack(truth,i)
            pos,q,alt,*words = rows[-1]
            values = [errors(int(x),expected) for x in words]
            print(seed,k,pos,q,alt,values)
            outs.append(values[-1])
        assert outs=={4804461:[(0,15),(4,15),(4,15)],4808248:[(0,9),(2,17),(0,0)]}[seed]
        proposal, = [l.split()[1:] for l in log if l.startswith('Proposal ')]
        assert proposal[0]==pos and int(proposal[1])==pack(pair[0][-1],block)
        print('proposal and retrained', [errors(int(w),expected) for w in proposal[1:]])
    assert seen=={4804461,4808248}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
