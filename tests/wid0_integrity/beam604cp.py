# SPDX-License-Identifier: GPL-3.0-or-later
"""Shadow beam audit. Every expansion is reconstructed from the score log."""
from moves604co import observe, build, kit, replay, Path, sys, np, cases, expand
from barrier604co import limits


def probe(f):
    observe(f)
    k = '    std::vector<int> result(channels);'
    kit.replace(f, k, r'''
    if(block==in.start_sym) {
        unsigned long long from604;
        auto input604=std::fopen("nearest.txt","r");
        if(!input604 || std::fscanf(input604,"%llu",&from604)!=1) std::abort();
        std::fclose(input604);
        using Entry604=std::pair<double,uint64_t>;
        std::vector<Entry604> frontier604={{score(from604),from604}};
        for(int depth=0;depth<5 && !frontier604.empty();depth++){
            std::vector<Entry604> children;
            for(auto parent:frontier604){
                std::fprintf(stderr,"Front604 %d %d %llu %a",int(flat604),depth,
                    (unsigned long long)parent.second,parent.first);
                auto visit604=[&](uint64_t w){
                    double q=score(w);
                    std::fprintf(stderr," %a",q);
                    if(q>parent.first) children.emplace_back(q,w);
                };
                for(int i=0;i<40;i++){
                    auto one=parent.second^(1ULL<<i);
                    visit604(one);
                    for(int j=0;j<i;j++) visit604(one^(1ULL<<j));
                }
                std::fputc('\n',stderr);
            }
            std::sort(children.rbegin(),children.rend());
            children.erase(std::unique(children.begin(),children.end()),children.end());
            if(children.size()>8) children.resize(8);
            frontier604.swap(children);
        }
    }
''' + k)


def beam(start, q, t, radius, width=8, depth=5):
    def key(w):
        return q[w], w

    def best_error(group):
        return min(((w^t).bit_count() for w in group), default=None)

    parents, incumbent = [start], start
    for j in range(depth):
        if not parents:
            break
        children = {v for w in parents for v in expand([w]) if q[v] > q[w]}
        ordered = sorted(children, key=key, reverse=True)
        kept = ordered[:width]
        incumbent = max([incumbent, *kept], key=key)
        viable = [i+1 for i, w in enumerate(ordered) if radius.get(w, 41) <= 2]
        yield j, parents, (len(children), best_error(children), best_error(kept),
                           viable[:8], (incumbent^t).bit_count())
        parents = kept


def audit(d):
    from tempfile import TemporaryDirectory
    from contextlib import chdir
    exe = d/'beam604cp'
    build(exe, probe)
    row = dict(cases())['low-29126417']
    base, _ = replay(d, d/'baseline', row)
    with np.load(d/'co-29126417-0-0.npz') as a:
        start = int(a['start'])
    with TemporaryDirectory() as tmp, chdir(tmp):
        Path('nearest.txt').write_text(str(start))
        obs, log = replay(d, exe, row)
    assert base == obs
    for arm in (0, 1):
        with np.load(d/f'co-29126417-{arm}-0.npz') as a:
            assert start == int(a['start'])
            t = int(a['target'])
            q = dict(zip(a['ids'].tolist(), a['scores'].tolist()))
            radius, _ = limits(q, start, t)
            greedy = dict(zip(a['steps'].ravel().tolist(), a['values'].ravel().tolist()))
        with np.load(d/f'cn-29126417-{arm}-0.npz') as a:
            leader = int(a['winner'])
            assert a['pool'][0] == leader and a['target'] == t
            native = dict(zip(a['ids'].tolist(), a['scores'].max(1).tolist()))
        for w, value in [*greedy.items(), *native.items()]:
            assert q.setdefault(w, value) == value
        logs = {}
        for line in log:
            if not line.startswith(f'Front604 {arm} '):
                continue
            _, _, j, w, *scores = line.split()
            w = int(w)
            logs.setdefault(int(j), []).append(w)
            assert len(scores) == 821
            for v, raw in zip([w, *expand([w])], scores):
                value = float.fromhex(raw)
                assert q.setdefault(v, value) == value
        for label, w in [('native', leader), ('nearest', start)]:
            steps = list(beam(w, q, t, radius))
            if label == 'nearest':
                assert logs == {j: parents for j, parents, _ in steps}
            print(arm, label, [r for _, _, r in steps], flush=True)
        np.savez(d/f'cp-{arm}.npz', ids=list(q), scores=list(q.values()), start=start, target=t)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(Path(sys.argv[1]).resolve())
