# SPDX-License-Identifier: GPL-3.0-or-later
"""Fit every union proposal using one receiver-visible delay magnitude."""
from contextlib import chdir
from tempfile import TemporaryDirectory

from blind604di import (GRID, probe, build, kit, Path, sys, np, choose, patch,
                        fragment604ac, arguments, replay, pack)
from oracle604do import CASES, roster


def observer(f):
    probe(f)
    s = f.read_text()
    k = 'inline std::vector<int> walsh_recover('
    code = s[s.index('inline double fixed604dh('):s.index(k)]
    part, _ = code.split('    return score(word604);')
    part = part.replace('double fixed604dh(uint64_t word604,',
                        'double list604dr(long j604, const std::vector<uint64_t>& candidates,')
    kit.replace(f, k, part+r'''
    for(auto w : candidates)
        std::fprintf(stderr,"ListDR %ld %d %llu %a\n",j604,delay,
                     (unsigned long long)w,score(w));
    return 0.;
}
''' + k)
    key = '    std::vector<int> result(channels);'
    kit.replace(f, key, r'''
    if(!flat604){
        const long j = (block-in.start_sym)/(40*kWalshLen);
        char name[64];
        std::snprintf(name,sizeof(name),"union-%ld",j);
        if(auto file = std::fopen(name,"r")){
            std::vector<uint64_t> pool;
            unsigned long long v;
            while(std::fscanf(file,"%llu",&v)==1) pool.push_back(v);
            std::fclose(file);
            pool.push_back(initial);
            pool.push_back(best.second);
            double top=-1.;
            int mag=0;
            for(int lag=-24;lag<=24;lag++) if(lag){
                double q=fixed604dh(initial,24,in,block,timing,lag,s1,s2,code,original,increment);
                if(q>top){ top=q; mag=std::abs(lag); }
            }
            for(int lag : {-mag,mag})
                list604dr(j,pool,24,in,block,timing,lag,s1,s2,code,original,increment);
        }
    }
''' + key)


def order_words(words, values):
    assert values.shape == (len(words), 2) and np.isfinite(values).all()
    q = {}
    for w, pair in zip(words, values, strict=True):
        assert q.setdefault(w, tuple(pair)) == tuple(pair)
    return sorted(q, key=lambda w: (max(q[w]), w), reverse=True), q


def check(d, exe, order, record):
    t, truth, arms = record
    seed, pools = t[0], {}
    with TemporaryDirectory() as folder, chdir(folder):
        for j in CASES[seed][0]:
            with np.load(d/f'dq-{seed}-{j}.npz') as z:
                pools[j] = z['right'].tolist()
            assert len(set(pools[j])) == len(pools[j]) == 1536
            Path(f'union-{j}').write_text(''.join(f'{w}\n' for w in pools[j]))
        obs, log = replay(d, exe, (t, order))
    assert obs[1] == truth and list(obs[2][0]) == arms[0][:5]+arms[0][-1:]
    for j, pool in pools.items():
        line, = [s.split() for s in log if s.startswith(f'BlindDI {j} ')]
        a, b = map(int, line[3:5])
        grid = np.array(list(map(float.fromhex, line[5:]))).reshape(48, 2)
        lag = abs(choose(grid)[0][0])
        assert b == pack(arms[0][-1], j)
        words = pool+[a,b]
        rows = [s.split() for s in log if s.startswith(f'ListDR {j} ')]
        assert [(int(s[2]), int(s[3])) for s in rows] == [
            (l, w) for l in (-lag, lag) for w in words]
        values = np.array([float.fromhex(s[4]) for s in rows]).reshape(2,-1).T
        np.testing.assert_allclose(values[-2:].T, grid[abs(GRID)==lag], atol=1e-12, rtol=0)
        ranked, q = order_words(words, values)
        ref = pack(truth, j)
        win = ranked[0]
        print(seed, j, lag, len(q), [ranked.index(w)+1 for w in (ref,a,b)],
              (win^ref).bit_count(), round(max(q[win])-max(q[ref]), 9), flush=True)
        np.savez(d/f'dr-{seed}-{j}.npz', words=words, values=values, grid=grid, target=ref)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    exe = d/'grid604dr'
    build(exe, observer)
    with patch.object(fragment604ac, 'args', arguments):
        for order, record in roster(root)[:4]:
            check(d, exe, order, record)
