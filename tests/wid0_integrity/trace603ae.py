# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe union training before and after refinement. Never feed truth into RX."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from agree603ad import agree,build,change,run
from select603ac import cases
from truth603q import pack


def trace(s):
    s = agree(s)
    k = '        // Deep fades can leave a valid Short block boundary'
    s = change(s,k,'        const auto mid603 = refined;\n        const int before603=recoveries;\n'+k)
    k = '        if (weak_block && v != refined) break;'
    return change(s,k,r'''
        if(trial603 && ip->input_bits==40){
            auto first603=train603(v);
            auto second603=train603(mid603);
            std::fprintf(stderr,"Trace603 %ld %.12g %d %d",
                pos-nsym*kWalshLen,bq,alt_wins,recoveries-before603);
            for(auto word:{v,mid603,first603,second603,refined}){
                unsigned long long bits=0;
                for(int i=0;i<40;++i)bits|=uint64_t(word[i])<<i;
                std::fprintf(stderr," %llu",bits);
            }
            std::fputc('\n',stderr);
        }
'''+k)


def check(root,d):
    build(d,trace)
    panel = {t[0]:(order,t,truth,p) for order,(t,truth,p) in cases(root)}
    from agree603ad import panel as controls
    panel.update({t[0]:(order,t,truth,p) for order,(t,truth,p) in controls(root)})
    for seed in (4900245,4806902,4801301):
        order,t,truth,(a,p) = panel[seed]
        with TemporaryDirectory() as tmp:
            _,(_,ref,(c,)),log = run(t[:-1]+['2'],order,Path(tmp)/'wave',exe=d/'probe')
        assert truth==ref and a[:5]==p[:5]==c[:5] and c[3]==len(truth)*4
        expected = truth if seed!=4900245 else truth[:30]+a[-1][30:40]+truth[40:]
        assert c[-1]==expected
        rows = [l.split()[1:] for l in log if l.startswith('Trace603 ')]
        assert len(rows)==c[4] and sum(int(row[3]) for row in rows)==c[5]
        for i,row in enumerate(rows[:len(truth)//10]):
            words = list(map(int,row[4:]))
            assert words[-1]==pack(c[-1],i) and len(words)==5
            errors = [(w^pack(truth,i)).bit_count() for w in words]
            print(seed,i,*row[:4],errors,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(*map(Path,sys.argv[1:]))
