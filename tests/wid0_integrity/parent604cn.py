# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit one additional parent after the native search has finished."""
from contextlib import chdir
from tempfile import TemporaryDirectory
from collections import defaultdict
from alignment604cd import build, instrument, kit, pack, expand, replay, Path, sys, np
from dynamic604cg import case, cases

BLOCKS = {29126417: {0: 21}, 30126424: {3: 0, 4: 0, 8: 16},
          29126412: {3: 24}, 29126415: {0: 23, 4: 27}, 29126416: {2: 16}}


def probe(f):
    instrument(f)
    k = '    std::vector<int> result(channels);'
    kit.replace(f, k, r'''
    // Diagnostic scores only. No write to best, ranked or decoder state.
    const long j604 = (block-in.start_sym)/(40*kWalshLen);
    auto f604 = std::fopen("shadow.txt","r");
    if(!f604) std::abort();
    long label604;
    unsigned long long w604;
    while(std::fscanf(f604,"%ld %llu",&label604,&w604)==2) {
        if(label604!=j604) continue;
        (void)score(w604);
        for(int a=0;a<40;a++){
            auto one=w604^(1ULL<<a);
            (void)score(one);
            for(int b=0;b<a;b++) (void)score(one^(1ULL<<b));
        }
    }
    std::fclose(f604);
''' + k)


def search(pool, values):
    key = lambda w: (values[w], w)
    ordered = sorted(pool, key=key, reverse=True)
    visited = set(ordered).union(expand(ordered[:8]))
    return ordered, visited, max(visited, key=key)


def compare(pool, rows, t, delivered):
    n = len(pool)
    assert n == 1537 and len(rows) == n+8*820+821
    ids = [w for w, _ in rows]
    scores = {}
    for w, v in rows:
        assert len(v) == 3 and np.isfinite(v).all()
        assert scores.setdefault(w, v) == v
    q = {w: max(v) for w, v in scores.items()}
    p, visited, best = search(ids[:n], q)
    assert p == pool and best == delivered
    assert ids[n:-821] == list(expand(p[:8]))
    assert ids[-821:] == [t, *expand([t])]
    added, new, winner = search(pool if t in pool else pool+[t], q)
    assert new <= q.keys()
    near = ids[-820:]
    local = max(near, key=lambda w: (q[w], w))
    margin = q[t]-max(q[w] for w in visited if w != t)
    return (added.index(t)+1, len(visited), len(new), (t^winner).bit_count(),
            round(margin, 9), sum(q[w] > q[t] for w in near),
            (t^local).bit_count(), round(q[t]-q[local], 9), round(q[t]-q[winner], 9))


def audit(d, exe, seed, blocks, *, row=None):
    if row is None:
        row = case(seed) if seed == 30126424 else dict(cases())[f'low-{seed}']
    assert row[0] == seed
    base, _ = replay(d, d/'baseline', row)
    with TemporaryDirectory() as tmp, chdir(tmp):
        Path('shadow.txt').write_text(''.join(f'{j} {pack(base[1], j)}\n' for j in blocks))
        obs, log = replay(d, exe, row)
    assert base == obs
    _, truth, arms = base
    groups, pools, trace = defaultdict(list), {}, defaultdict(list)
    for line in log:
        x = line.split()
        if not x or x[0] not in ('Trace', 'Align604', 'Ranked'):
            continue
        arm, p = key = tuple(map(int, x[1:3]))
        if x[0] == 'Trace':
            trace[arm].append(p)
        elif x[0] == 'Ranked':
            pools[key] = list(map(int, x[5:]))
        else:
            groups[key].append((int(x[3]), tuple(map(float.fromhex, x[4:]))))
    for j, errors in blocks.items():
        for arm in (0, 1):
            key = arm, trace[arm][j]
            t, w = pack(truth, j), pack(arms[arm][-1], j)
            assert (t^w).bit_count() == errors
            result = compare(pools[key], groups[key], t, w)
            if seed == 29126417:
                assert abs(result[4]-.001518301) < 1e-8
            print(seed, j, arm, result, flush=True)
            np.savez(d/f'cn-{seed}-{arm}-{j}.npz', pool=pools[key], target=t, winner=w,
                     ids=[i for i, _ in groups[key]], scores=[v for _, v in groups[key]])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[1]).resolve()
    exe = d/'parent604cn'
    build(exe, probe)
    for seed, blocks in BLOCKS.items():
        audit(d, exe, seed, blocks)
