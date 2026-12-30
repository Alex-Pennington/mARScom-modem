# SPDX-License-Identifier: GPL-3.0-or-later
"""Score all coherent entries in shadow. Never change the returned word."""
from coverage604ae import Path,sys,cases,replay,pack,kit,build,EXPECTED

TARGETS = {'low-29126416':2,'low-29126415':0,'control2':0}


def observe(f):
    k = 'const std::vector<int>& original, int increment) {'
    kit.replace(f,k,k.replace('increment)','increment, const std::vector<uint64_t>& shadow)'))
    k = '        // Deep fades can leave a valid Short block boundary'
    kit.replace(f,k,r'''
        std::vector<uint64_t> shadow;
        if(ip->input_bits==40){
            walsh_visit_paths(s1,s2,code,[&](const auto& bits){
                uint64_t w=0;
                for(int i=0;i<40;++i)w|=uint64_t(bits[i])<<i;
                shadow.push_back(w);
            });
        }
'''+k)
    k = 's1, s2, code, refined, ip->increment);'
    kit.replace(f,k,k.replace('increment);','increment, shadow);'))
    k = '    std::vector<int> result(channels);'
    kit.replace(f,k,r'''
    auto trial=best;
    for(auto w:shadow){
        double q=score(w);
        trial=std::max(trial,std::make_pair(q,w));
        std::fprintf(stderr,"Fit %d %ld %llu %a\n",int(flat604),block,(unsigned long long)w,q);
    }
    std::fprintf(stderr,"Trial %d %ld %llu %a %llu %a\n",int(flat604),block,
        (unsigned long long)best.second,best.first,(unsigned long long)trial.second,trial.first);
'''+k)
    k = '        if (weak_block && v != refined) break;'
    kit.replace(f,k,r'''
        std::fprintf(stderr,"Index %d %ld\n",int(flat604),pos-nsym*kWalshLen);
'''+k)


def audit(log,i,j,arm,truth):
    positions = [l.split()[2] for l in log if l.startswith(f'Index {i} ')]
    assert len(positions)==arm[4]
    pos = positions[j]
    raw, = [l.split()[3:] for l in log if l.startswith(f'Trial {i} {pos} ')]
    old,trial = [(float.fromhex(raw[k+1]),int(raw[k])) for k in (0,2)]
    assert old[1]==pack(arm[-1],j)
    rows = [l.split()[3:] for l in log if l.startswith(f'Fit {i} {pos} ')]
    pool = {int(w):float.fromhex(q) for w,q in rows}
    assert len(pool)==len(rows)==1536
    ranked = sorted(((q,w) for w,q in pool.items()),reverse=True)
    assert max(old,ranked[0])==trial
    ref = pack(truth,j)
    rank = ranked.index((pool[ref],ref))+1
    print(i,j,'rank',rank,'truth-native',round(pool[ref]-old[0],9),
          'truth-best other',round(pool[ref]-max(q for q,w in ranked if w!=ref),9),
          'native/trial errors',[(ref^x[1]).bit_count() for x in (old,trial)],flush=True)


def report(d):
    if not (d/'baseline').exists():
        kit.build(d/'baseline')
    build(d/'fit',observe)
    for name,j in TARGETS.items():
        row = list(dict(cases())[name])
        if name=='control2':
            row[4] = 1
        base,_ = replay(d,d/'baseline',row)
        actual,log = replay(d,d/'fit',row)
        assert base==actual
        _,truth,(a,b) = actual
        assert a==b and a[:4]==(1,1,1,len(truth)*4)
        n = 15 if name=='control2' else EXPECTED[name]
        assert (int(truth,16)^int(a[-1],16)).bit_count()==n
        print(name,flush=True)
        for i,arm in enumerate((a,b)):
            audit(log,i,j,arm,truth)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
