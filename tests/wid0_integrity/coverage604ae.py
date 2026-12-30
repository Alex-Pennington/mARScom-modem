# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate list coverage from ranking on the 604ad wrong blocks."""
from shared604ad import Path,sys,cases,replay,pack,kit,build,EXPECTED
from fragment604ac import instrument


def observe(f):
    instrument(f)
    k = '    std::vector<int> result(channels);'
    kit.replace(f,k,r'''
    std::fprintf(stderr,"Ranked %d %ld %llu %llu",int(flat604),block,
                 (unsigned long long)initial,(unsigned long long)best.second);
    for(const auto& candidate:ranked)
        std::fprintf(stderr," %llu",(unsigned long long)candidate.second);
    std::fputc('\n',stderr);
'''+k)


def distances(ref,ranked):
    initial = min((ref^w).bit_count() for w in ranked)
    parent = min((ref^w).bit_count() for w in ranked[:8])
    return initial,parent,min(initial,max(0,parent-2))


def check(truth,arm,i,log):
    trace = [list(map(int,x.split()[2:])) for x in log if x.startswith(f'Trace {i} ')]
    search = [list(map(int,x.split()[2:])) for x in log if x.startswith(f'Ranked {i} ')]
    assert len(trace)==arm[4] and len(set(s[0] for s in search))==len(search)
    by_pos = {p:(mid,win,pool) for p,mid,win,*pool in search}
    for j,(p,stop,first,mid,win) in enumerate(trace):
        if p in by_pos:
            incoming,best,pool = by_pos.pop(p)
            assert mid==incoming and mid in pool and win==best and not stop
            assert distances(win,pool)[2]==0
        else:
            pool = None
        if (j+1)*10>len(truth):
            continue
        assert win==pack(arm[-1],j)
        ref = pack(truth,j)
        if pool or win!=ref:
            print(i,j,(win^ref).bit_count(),len(pool) if pool else 0,
                  distances(ref,pool) if pool else 'no search',flush=True)
    assert not by_pos


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'ranked',observe)
    for name,n in EXPECTED.items():
        row = dict(cases())[name]
        base,_ = replay(d,d/'baseline',row)
        actual,log = replay(d,d/'ranked',row)
        assert base==actual
        _,truth,(a,b) = actual
        assert a==b and a[:4]==(1,1,1,len(truth)*4)
        assert (int(truth,16)^int(a[-1],16)).bit_count()==n
        print(name,flush=True)
        for i,arm in enumerate((a,b)):
            check(truth,arm,i,log)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
