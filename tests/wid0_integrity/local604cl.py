# SPDX-License-Identifier: GPL-3.0-or-later
"""Window-level proposal coverage from the original WID recovery observations."""
from coverage604ae import build, observe, kit
from dynamic604cg import case, replay, np, sys, Path, pack
from list514 import outputs, digits


def instrument(f):
    observe(f)
    key = '            visit(bits);'
    kit.replace(f, key, r'''
            unsigned long long w604=0;
            for(int i=0;i<n;i++) w604|=(unsigned long long)bits[i]<<i;
            std::fprintf(stderr,"PathCL %d %d %llu %a\n",start,rank,w604,metric[start][rank]);
''' + key)
    key = '            if (recovery_delay)\n                refined = walsh_recover'
    kit.replace(f, key, r'''
            if (recovery_delay) {
                std::fprintf(stderr,"InputCL %d %d",int(flat604),int(ip->increment));
                for(auto x:blk) std::fprintf(stderr," %a",x);
                for(int j=0;j<40;j++) std::fprintf(stderr," %a %a",s1[j],s2[j]);
                std::fputc('\n',stderr);
            }
''' + key)


def contributions(words, soft):
    bits = (np.asarray(words)[:, None] >> np.arange(40)) & 1
    reg = sum(np.roll(bits, k, axis=1) << k for k in range(7))
    a, b = outputs(reg)
    return (1-2*a)*soft[:, 0] + (1-2*b)*soft[:, 1]


def checked(raw, paths, ranked):
    assert len(paths) == 1536 and len(ranked) == 1537
    assert int(raw[1]) == 11 and len(raw) == 162
    data = np.array(list(map(float.fromhex, raw[2:])))
    soft = data[80:].reshape(40, 2)
    np.testing.assert_array_equal(data[np.arange(80)*11 % 80], soft.ravel())
    words = np.array([int(x[2]) for x in paths])
    assert len(set(words)) == 1536 and set(words) <= set(ranked)
    assert [(int(x[0]), int(x[1])) for x in paths] == [divmod(i, 24) for i in range(1536)]
    state = sum(((words >> (39-k)) & 1) << k for k in range(6))
    np.testing.assert_array_equal(state, np.arange(1536)//24)
    metrics = np.array([float.fromhex(x[3]) for x in paths])
    np.testing.assert_array_equal(contributions(words, soft).cumsum(1)[:, -1], metrics)
    assert np.all(np.diff(metrics.reshape(64, 24), axis=1) <= 0)
    symbols = digits((words[:, None] >> np.arange(40)) & 1)
    signs = 1-2*np.stack((symbols >> 1, symbols & 1), axis=-1)
    np.testing.assert_allclose((signs*data[:80].reshape(40, 2)).sum((1, 2)), metrics,
                               rtol=1e-12, atol=1e-10)
    return soft


def extract(d, exe, seed, blocks):
    base, _ = replay(d, d/'baseline', case(seed))
    obs, log = replay(d, exe, case(seed))
    assert obs == base
    _, t, arms = obs
    seen = set()
    traces = {i: [s.split()[2] for s in log if s.startswith(f'Trace {i} ')] for i in (0, 1)}
    paths = []
    for line in log:
        x = line.split()
        if not x:
            continue
        if x[0] == 'InputCL':
            assert not paths
            raw = x[1:]
        elif x[0] == 'PathCL':
            paths.append(x[1:])
        elif x[0] == 'Ranked':
            arm = int(x[1])
            assert arm == int(raw[0])
            j = traces[arm].index(x[2])
            ranked = np.array(list(map(int, x[5:])))
            soft = checked(raw, paths, ranked)
            paths = []
            if j not in blocks:
                continue
            target = pack(t, j)
            winner = int(x[4])
            assert winner == pack(arms[arm][-1], j)
            assert (winner^target).bit_count() == blocks[j]
            assert (arm, j) not in seen
            seen.add((arm, j))
            np.savez(d/f'cl-{seed}-{arm}-{j}.npz', ranked=ranked, soft=soft, target=target)
            print(seed, arm, j, len(set(ranked)), flush=True)
    assert not paths and seen == {(a, j) for a in (0, 1) for j in blocks}


def capture(d):
    exe = d/'local604cl'
    build(exe, instrument)
    extract(d, exe, 29126417, {0: 21})
    extract(d, exe, 30126424, {3: 0, 4: 0, 8: 16})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    capture(Path(sys.argv[1]).resolve())
