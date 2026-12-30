# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed-pair delay diagnostic in a temporary build only."""
from archive604de import (np, Path, sys, arguments, CALLS, replay, roster, pack,
                          patch, fragment604ac, build)
from fragment604ac import kit


def observe(f):
    ch = f.parents[1]/'channel/appe_channel.h'
    ch.write_text('inline int spacing604dh = 0;\n'+ch.read_text())
    key = '            st.delay_samples.push_back((int)L);'
    kit.replace(ch, key, key+r'''
            std::fprintf(stderr,"GeneratedDH %ld\n",L);
            if(pi==1) spacing604dh = int(L);''')
    src = f.read_text()
    k = 'inline std::vector<int> walsh_recover('
    head = src[src.index(k):src.index('    auto pack = []', src.index(k))]
    head = head.replace(k, 'inline double fixed604dh(uint64_t word604, int bound604, ')
    head = head.replace('std::abs(delay) + timing_radius', 'bound604 + timing_radius')
    head = head.replace('if (count < step) return original;', 'if (count < step) std::abort();')
    assert 'bound604 + timing_radius' in head and 'return original;' not in head
    kit.replace(f, k, head+'    return score(word604);\n}\n\n'+k)
    key = '    std::vector<int> result(channels);'
    kit.replace(f, key, r'''
    if(!flat604){
        int gen = spacing604dh;
        int limit = std::max(std::abs(delay),gen);
        std::fprintf(stderr,"SpacingDH %ld %d %d %llu %llu",
            long((block-in.start_sym)/(40*kWalshLen)),delay,gen,
            (unsigned long long)initial,(unsigned long long)best.second);
        for(int ix=0;ix<4;ix++){
            int lag=ix<2 ? delay : ix==2 ? gen : -gen;
            int bound=ix==0 ? std::abs(delay) : limit;
            for(uint64_t w:std::array<uint64_t,2>{{initial,best.second}}){
                auto v=fixed604dh(w,bound,in,block,timing,lag,s1,s2,code,original,increment);
                std::fprintf(stderr," %a",v);
            }
        }
        std::fputc('\n',stderr);
    }
''' + key)


def margins(scores):
    assert scores.shape == (4, 2) and np.isfinite(scores).all()
    return np.diff(np.vstack((scores, scores[2:].max(0))), axis=1).ravel()


def report(root, d):
    build(d/'spacing604dh', observe)
    seen = []
    for order, level, _, _, r in roster(root):
        if level != -3:
            continue
        t, truth, records = r
        seed, row = t[0], (t, order)
        seen.append(seed)
        j = CALLS[seed]
        with patch.object(fragment604ac, 'args', arguments):
            base, _ = replay(d, d/'baseline', row)
            obs, log = replay(d, d/'spacing604dh', row)
        assert obs == base and truth == base[1]
        assert list(obs[2][0]) == records[0][:5]+records[0][-1:]
        line, = [s.split() for s in log if s.startswith(f'SpacingDH {j} ')]
        delay, gen, incoming, win = map(int, line[2:6])
        assert [int(s.split()[1]) for s in log if s.startswith('GeneratedDH ')] == [0, gen]
        assert gen == round(t[4]*9.6) and win == pack(obs[2][0][-1], j)
        scores = np.array(list(map(float.fromhex, line[6:]))).reshape(4, 2)
        with np.load(d/f'df-{seed}-0.npz') as z:
            full = z['mat'].sum(1)/z['energy'].sum(0)
            np.testing.assert_allclose(scores[0], full.max(1), rtol=0, atol=1e-12)
            assert [(w^pack(truth,j)).bit_count() for w in (incoming, win)] == z['errors'].tolist()
        print(seed, j, delay, gen, margins(scores).round(9).tolist(), flush=True)
    assert seen == list(CALLS)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
