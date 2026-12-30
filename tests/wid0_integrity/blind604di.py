# SPDX-License-Identifier: GPL-3.0-or-later
"""Maximize each fixed word over the same timing and signed delay grid."""
from spacing604dh import (np, Path, sys, kit, observe, build, replay, pack, roster,
                          patch, fragment604ac, arguments, CALLS)

GRID = np.array([x for x in range(-24, 25) if x])


def probe(f):
    observe(f)
    key = '    std::vector<int> result(channels);'
    kit.replace(f, key, r'''
    if(!flat604){
        std::fprintf(stderr,"BlindDI %ld %d %llu %llu",
            long((block-in.start_sym)/(40*kWalshLen)),delay,
            (unsigned long long)initial,(unsigned long long)best.second);
        for(int lag=-24;lag<=24;lag++){
            if(!lag) continue;
            for(uint64_t w:std::array<uint64_t,2>{{initial,best.second}}){
                auto v=fixed604dh(w,24,in,block,timing,lag,s1,s2,code,original,increment);
                std::fprintf(stderr," %a",v);
            }
        }
        std::fputc('\n',stderr);
    }
''' + key)


def choose(scores):
    assert scores.shape == (len(GRID), 2) and np.isfinite(scores).all()
    winners = scores.argmax(0)
    return GRID[winners].tolist(), float(scores[winners[1], 1]-scores[winners[0], 0])


def report(root, d):
    exe = d/'blind604di'
    build(exe, probe)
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
            obs, log = replay(d, exe, row)
        assert obs == base and truth == obs[1]
        assert list(obs[2][0]) == records[0][:5]+records[0][-1:]
        line, = [s.split() for s in log if s.startswith(f'BlindDI {j} ')]
        delay, incoming, win = map(int, line[2:5])
        assert delay in GRID and win == pack(obs[2][0][-1], j)
        scores = np.array(list(map(float.fromhex, line[5:]))).reshape(-1, 2)
        lags, gap = choose(scores)
        # Only now compare against measured and generated spacing.
        native = scores[GRID == delay][0]
        old, = [s.split() for s in log if s.startswith(f'SpacingDH {j} ')]
        assert list(map(int, old[4:6])) == [incoming, win]
        gen = int(old[3])
        known = scores[abs(GRID) == gen].max(0)
        with np.load(d/f'df-{seed}-0.npz') as z:
            full = z['mat'].sum(1)/z['energy'].sum(0)
            np.testing.assert_allclose(list(map(float.fromhex, old[6:8])), full.max(1),
                                       rtol=0, atol=1e-12)
        print(seed, j, delay, lags, 'measured, known, blind',
              np.array([native[1]-native[0], known[1]-known[0], gap]).round(9).tolist(),
              flush=True)
        np.savez(d/f'di-{seed}.npz', grid=GRID, scores=scores)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
