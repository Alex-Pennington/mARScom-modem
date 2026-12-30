# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare strictly improving truth-directed paths and greedy unrestricted moves."""
from coverage604ae import observe
from parent604cn import kit, build, np, Path, sys, cases, replay, pack, expand, chdir, TemporaryDirectory


def instrument(f):
    observe(f)
    k = '    std::vector<int> result(channels);'
    kit.replace(f, k, r'''
    auto file604 = std::fopen("starts.txt","r");
    if(!file604) std::abort();
    long j604;
    int arm604;
    unsigned long long base604, correct604;
    while(std::fscanf(file604,"%d %ld %llu %llu",&arm604,&j604,&base604,&correct604)==4){
        if(arm604!=int(flat604) || j604!=(block-in.start_sym)/(40*kWalshLen)) continue;
        // Emit the entire correction subcube, including the empty subset.
        auto mask=base604^correct604;
        auto emit=[&](unsigned long long w){
            const double q=score(w);
            std::fprintf(stderr," %llu %a",w,q);
            return std::make_pair(q,w);
        };
        std::fprintf(stderr,"CubeCO %d %ld",arm604,j604);
        for(auto sub=mask;;sub=(sub-1)&mask){
            emit(base604^sub);
            if(!sub) break;
        }
        std::fputc('\n',stderr);
        auto current=base604;
        for(int it=0;it<5;it++){
            std::fprintf(stderr,"StepCO %d %ld",arm604,j604);
            auto leader=emit(current);
            for(int i=0;i<40;i++){
                auto one=current^(1ULL<<i);
                leader=std::max(leader,emit(one));
                for(int k=0;k<i;k++) leader=std::max(leader,emit(one^(1ULL<<k)));
            }
            std::fputc('\n',stderr);
            if(leader.first<=score(current)) break;
            current=leader.second;
        }
    }
    std::fclose(file604);
''' + k)


def reach(values, start, truth, width):
    """Minimum number of improving edits restricted to remaining mistakes."""
    dist = {start: 0}
    for w in sorted(values, key=lambda v: -(v^truth).bit_count()):
        if w not in dist:
            continue
        bits = [1 << i for i in range(40) if ((w^truth) >> i) & 1]
        edits = bits.copy()
        if width == 2:
            edits.extend(x^y for i, x in enumerate(bits) for y in bits[:i])
        for e in edits:
            if values[w^e] > values[w]:
                dist[w^e] = min(dist.get(w^e, 41), dist[w]+1)
    return dist.get(truth), min((v^truth).bit_count() for v in dist)


def parse(row):
    ids = list(map(int, row[::2]))
    q = list(map(float.fromhex, row[1::2]))
    assert len(ids) == len(q) == len(set(ids)) and np.isfinite(q).all()
    return dict(zip(ids, q))


def check(d, exe, seed, blocks):
    labels, old, pools = {}, {}, {}
    for j in blocks:
        for a in (0, 1):
            with np.load(d/f'cn-{seed}-{a}-{j}.npz') as data:
                p, t = data['pool'].tolist(), int(data['target'])
                start = min(p, key=lambda w: (w^t).bit_count())
                key = a, j
                labels[key] = (start, t)
                pools[key] = p
                old[key] = dict(zip(data['ids'].tolist(), data['scores'].max(1).tolist()))
    row = dict(cases())[f'low-{seed}']
    base, _ = replay(d, d/'baseline', row)
    with TemporaryDirectory() as tmp, chdir(tmp):
        Path('starts.txt').write_text(''.join(f'{a} {j} {w} {t}\n' for (a, j), (w, t) in labels.items()))
        obs, log = replay(d, exe, row)
    assert base == obs
    for (a, j), (w, t) in labels.items():
        p = pools[a, j]
        assert pack(obs[1], j) == t
        pos = [s.split()[2] for s in log if s.startswith(f'Trace {a} ')][j]
        native, = [s.split()[5:] for s in log if s.startswith(f'Ranked {a} {pos} ')]
        assert list(map(int, native)) == p
        cube, = [parse(s.split()[3:]) for s in log if s.startswith(f'CubeCO {a} {j} ')]
        n = (w^t).bit_count()
        assert len(cube) == 2**n and all((v^w) & ~(t^w) == 0 for v in cube)
        steps = [parse(s.split()[3:]) for s in log if s.startswith(f'StepCO {a} {j} ')]
        cache = old[a, j]
        for m in [cube, *steps]:
            for v, q in m.items():
                assert cache.setdefault(v, q) == q
        selected = w
        errors = [n]
        stopped = False
        assert 1 <= len(steps) <= 5
        for m in steps:
            assert not stopped and list(m) == [selected, *expand([selected])]
            best = max(m, key=lambda v: (m[v], v))
            if m[best] <= m[selected]:
                stopped = True
            else:
                selected = best
                errors.append((selected^t).bit_count())
        assert stopped or len(steps) == 5
        print(seed, j, a, 'rank', p.index(w)+1, 'restricted', reach(cube, w, t, 1),
              reach(cube, w, t, 2), 'greedy', errors, 'stopped', stopped, flush=True)
        np.savez(d/f'co-{seed}-{a}-{j}.npz', ids=list(cube), scores=list(cube.values()),
                 start=w, target=t, steps=[list(s) for s in steps], values=[list(s.values()) for s in steps])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[1]).resolve()
    exe = d/'moves604co'
    build(exe, instrument)
    for seed, blocks in [(29126417, [0]), (29126415, [0, 4]), (29126412, [3]), (29126416, [2])]:
        check(d, exe, seed, blocks)
