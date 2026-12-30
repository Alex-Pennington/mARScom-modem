# SPDX-License-Identifier: GPL-3.0-or-later
"""Log stock visits, then separately measure reference fit after native selection."""
import os
from oracle604do import CASES, roster, Path, sys, np, GRID, pack
from coupled604dn import patch, fragment604ac, kit, arguments, build, replay
from blind604di import probe


def observe(f):
    probe(f)
    k = '    auto pack = [](const std::vector<int>& v) {'
    before, after = f.read_text().split(k)
    prefix, tail = before.split('inline std::vector<int> walsh_recover(')
    end = '        return best;'
    assert tail.count(end) == 1
    tail = tail.replace(end, r'''
        if(!flat604)
            std::fprintf(stderr,"VisitDP %ld %llu %a\n",
                long((block-in.start_sym)/(40*kWalshLen)),(unsigned long long)word,best);
''' + end)
    f.write_text(prefix+'inline std::vector<int> walsh_recover('+tail+k+after)
    point = '    std::vector<int> result(channels);'
    kit.replace(f, point, r'''
    if(!flat604){
        long j = (block-in.start_sym)/(40*kWalshLen);
        char name[64];
        std::snprintf(name,sizeof(name),"REF604DP_%ld",j);
        const auto ref = std::getenv(name);
        if(ref){
            const auto word = std::strtoull(ref,nullptr,10);
            std::fprintf(stderr,"RefDP %ld",j);
            for(int lag=-24;lag<=24;lag++) if(lag){
                double v=fixed604dh(word,24,in,block,timing,lag,s1,s2,code,original,increment);
                std::fprintf(stderr," %a",v);
            }
            std::fputc('\n',stderr);
        }
    }
''' + point)


def grade(visits, truth, initial, winner):
    distinct = {}
    for word, score in visits:
        assert np.isfinite(score) and distinct.setdefault(word, score) == score
    assert initial in distinct
    order = sorted(distinct, key=lambda w: (distinct[w], w), reverse=True)
    assert order[0] == winner
    pos = order.index(truth)+1 if truth in distinct else None
    return len(order), pos, min((w^truth).bit_count() for w in order)


def check(d, exe, order, record):
    t, truth, arms = record
    seed = t[0]
    blocks = CASES[seed][0]
    env = {f'REF604DP_{j}': str(pack(truth, j)) for j in blocks}
    with patch.object(fragment604ac, 'args', arguments), patch.dict(os.environ, env):
        obs, log = replay(d, exe, (t, order))
    assert obs[1] == truth and list(obs[2][0]) == arms[0][:5]+arms[0][-1:]
    for j in blocks:
        visits = [(int(w), float.fromhex(s)) for _, _, w, s in
                  (x.split() for x in log if x.startswith(f'VisitDP {j} '))]
        assert len(visits) == 1537+820*8
        line, = [x.split() for x in log if x.startswith(f'BlindDI {j} ')]
        a, b = map(int, line[3:5])
        target = pack(truth, j)
        assert b == pack(arms[0][-1], j)
        native = grade(visits, target, a, b)
        row, = [x.split() for x in log if x.startswith(f'RefDP {j} ')]
        ref = np.array(list(map(float.fromhex, row[2:])))
        q = np.array(list(map(float.fromhex, line[5:]))).reshape(48, 2)
        assert ref.shape == GRID.shape and np.isfinite(ref).all()
        with np.load(d/f'dj-{seed}-{j}.npz') as z:
            np.testing.assert_allclose(q, z['scores'], rtol=0, atol=1e-12)
            assert (a,b) == (int(z['initial']),int(z['winner']))
        if target == a:
            np.testing.assert_array_equal(ref, q[:, 0])
        print(seed, j, native, int(GRID[ref.argmax()]),
              (q.max(0)-ref.max()).round(9).tolist(), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    exe = d/'visits604dp'
    build(exe, observe)
    for order, record in roster(root)[:4]:
        check(d, exe, order, record)
