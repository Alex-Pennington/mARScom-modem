# SPDX-License-Identifier: GPL-3.0-or-later
"""Score a reference after the proposal and prediction margin are fixed."""
from math import isfinite
import os
from unittest.mock import patch
from marker603ak import build,change,trace,Path,sys,TemporaryDirectory,pack,run
from ending603ay import remaining


def observer(s):
    k = '            if(cv<=0){'
    return change(trace(s),k,r'''
            {
                const auto word=std::strtoull(std::getenv("W603AZ"),nullptr,10);
                int all=41,top=41;
                for(size_t j=0;j<ranked.size();++j){
                    int d=__builtin_popcountll(ranked[j].second^word);
                    all=std::min(all,d);
                    if(j<shortlist)top=std::min(top,d);
                }
                double f=score(word),p=predict(word,0);
                std::fprintf(stderr,"Reach %ld %llu %llu %d %d %a %a %a %a\n",
                    block,(unsigned long long)initial,(unsigned long long)best.second,
                    all,top,f-score(initial),f-best.first,p-predict(initial,0),
                    p-predict(best.second,0));
            }
'''+k)


def check(order,r,j,d):
    t,truth,(a,p) = r
    w = pack(truth,j)
    with TemporaryDirectory() as tmp,patch.dict(os.environ,W603AZ=str(w)):
        _,(_,ref,(out,)),log = run(t[:-1]+['1'],order,Path(tmp)/'wave',exe=d/'probe')
    assert truth==ref and out==p[:8]+p[-1:]
    pos = [line.split()[2] for line in log if line.startswith('Stage 1 ')][j]
    row, = [line.split()[2:] for line in log if line.startswith('Reach '+pos+' ')]
    initial,best,dist,top = map(int,row[:4])
    assert initial==pack(p[-1],j) and best==pack(a[-1],j) and initial!=best
    gaps = [float.fromhex(x) for x in row[4:]]
    assert all(map(isfinite,gaps)) and gaps[1]<=gaps[0] and gaps[2]<=gaps[3]
    assert 0<=dist<=top<=40
    print(t[0],j,pos,(initial^best).bit_count(),dist,top,dist==0 or top<=2,
          *[round(x,8) for x in gaps],flush=True)


def report(root,d):
    targets = {4807938:3,4809573:3,4901320:1,4903740:0}
    build(d,observer)
    for order,r in remaining(root):
        if r[0][0] in targets:
            check(order,r,targets.pop(r[0][0]),d)
    assert not targets


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
