# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-selection coverage and score diagnostics on the last 40-bit block."""
import math
import os
from unittest.mock import patch
from marker603ak import (build,trace,change,Path,sys,TemporaryDirectory,targets,
                         run,pack)


def instrument(s):
    k = '                    if(take)return alt;'
    return change(trace(s),k,r'''
                    // The proposal and take flag are fixed before this audit.
                    auto target=std::strtoull(std::getenv("AUDIT603AL"),nullptr,10);
                    double ft=score(target), pt=predict(target,0);
                    std::fprintf(stderr,"Audit603 %ld %a %a %a %a",block,
                        ft-score(initial),ft-best.first,pt-predict(initial,0),
                        pt-predict(best.second,0));
                    for(int i=0;i<shortlist;++i){
                        auto u=ranked.at(i).second;
                        for(int j=0;j<channels;++j)label[j]=(u>>j)&1;
                        auto w=pack(train603(label));
                        std::fprintf(stderr," %d %d",__builtin_popcountll(u^target),
                            __builtin_popcountll(w^target));
                    }
                    std::fputc('\n',stderr);
'''+k)


def report(root,d,original):
    build(d,instrument)
    seen = set()
    for t,truth,pair in targets(root):
        seed = t[0]
        seen.add(seed)
        target = pack(truth+'4b65a5b2',len(truth)//10)
        args = t[:-1]+['2']
        with TemporaryDirectory() as tmp:
            _,before,_ = run(args,1,Path(tmp)/'control',exe=original)
            with patch.dict(os.environ,AUDIT603AL=str(target)):
                _,after,log = run(args,1,Path(tmp)/'audit',exe=d/'probe')
        assert before==after and after[1]==truth
        row, = [l.split()[1:] for l in log if l.startswith('Audit603 ')]
        gaps = list(map(float.fromhex,row[1:5]))
        assert all(map(math.isfinite,gaps))
        distances = list(map(int,row[5:]))
        assert len(distances)==16 and all(0<=x<=40 for x in distances)
        print(seed,row[0],'parents',distances[::2],'union',distances[1::2],
              'gaps',*[round(x,8) for x in gaps])
    assert seen=={4804461,4808248}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
