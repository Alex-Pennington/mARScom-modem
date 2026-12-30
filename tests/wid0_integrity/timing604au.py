# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare frozen union proposals at three native timing offsets, shadow only."""
import math
from hold604at import Path,sys,select,run,TemporaryDirectory,pack
from exposed603bf import observe,build,change

BLOCK = {4805214:1,4803830:9,4906208:4,4906082:5,4906350:9,4804290:4}


def instrument(s):
    s = change(observe(s),'Trainer train603) {',
               'Trainer train603, const std::vector<int>& first604) {')
    s = change(s,'ip->increment, train603);','ip->increment, train603, v);')
    key = '    if(best.second!=initial){'
    return change(s,key,r'''
    if(!use_predict){
        const auto u=pack(train603(first604)), v=pack(train603(original));
        std::fprintf(stderr,"Compare %ld",block);
        for(auto word:{best.second,u,v}){
            std::fprintf(stderr," %llu %a",(unsigned long long)word,score(word));
            for(int offset=-1;offset<=1;++offset)
                std::fprintf(stderr," %a",predict(word,offset));
        }
        std::fputc('\n',stderr);
    }
'''+key)


def choose(scores):
    stock = next(iter(scores))
    wins = []
    for column in zip(*scores.values(),strict=True):
        assert all(math.isfinite(x) for x in column)
        high = max(column)
        wins.append(list(scores)[column.index(high)] if column.count(high)==1 else None)
    assert len(wins)==4
    return (wins[1] if wins[1] is not None and wins[1:]==[wins[1]]*3 else stock),wins


def parse(log,j,arm):
    stages = [l.split() for l in log if l.startswith('Stage 0 ')]
    pos = stages[j][2]
    rows = [l.split() for l in log if l.startswith('Compare ')]
    assert len(rows)==len({r[1] for r in rows})==arm[5]
    line, = [r[2:] for r in rows if r[1]==pos]
    assert len(line)==15
    words = list(map(int,line[::5]))
    assert words==[int(stages[j][-1]),*map(int,stages[j][-3:-1])]
    assert words[0]==pack(arm[-1],j)
    scores = {}
    for i,w in enumerate(words):
        values = tuple(map(float.fromhex,line[5*i+1:5*i+5]))
        assert scores.setdefault(w,values)==values
    return scores


def report(root,d):
    build(d,instrument)
    seen = set()
    for order,_,(t,truth,pair) in select(root):
        seed = t[0]
        if seed not in BLOCK:
            continue
        j = BLOCK[seed]
        assert seed not in seen
        seen.add(seed)
        with TemporaryDirectory() as folder:
            wave = Path(folder)/'wave'
            base,record,_ = run(t,order,wave)
            digest,row,log = run(t,order,wave,exe=d/'probe')
        assert base==digest and row==record
        _,ref,arms = row
        assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
        scores = parse(log,j,arms[0])
        pick,wins = choose(scores)
        target = pack(truth,j)
        labels = dict(zip(scores,'SAB'))
        print(seed,j,'errors',[(w^target).bit_count() for w in scores],
              'fit and offsets',''.join(labels.get(w,'-') for w in wins),
              'pick',labels[pick],flush=True)
        for w,v in scores.items():
            print(labels[w],*[x-y for x,y in zip(v,next(iter(scores.values())))],flush=True)
    assert seen==set(BLOCK)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
