# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay recovery ordering from normalized scores at each native timing offset."""
from collections import defaultdict

import numpy as np

from coverage604ae import build, kit, pack, observe
from stage604cc import Path, sys, cases, SEEDS, replay


def instrument(f):
    observe(f)
    key = '            if (energy[j] > 0) best = std::max(best, explained[j] / energy[j]);'
    kit.replace(f, key, key + r'''
        std::fprintf(stderr,"Align604 %d %ld %llu",int(flat604),block,(unsigned long long)word);
        for(int j=0;j<alignments;++j)
            std::fprintf(stderr," %a",energy[j]>0 ? explained[j]/energy[j] : 0.);
        std::fputc('\n',stderr);''')


def expand(parents):
    for parent in parents:
        for i in range(40):
            one = parent ^ (1 << i)
            yield one
            for j in range(i):
                yield one ^ (1 << j)


def rank(rows, pool, target, emitted):
    initial = len(pool)
    assert initial == 1537 and len(rows) == initial+8*820
    scores = {}
    for w, s in rows:
        assert len(s) == 3 and np.isfinite(s).all()
        if w in scores:
            assert scores[w] == s
        scores[w] = s

    def key(w):
        return max(scores[w]), w

    assert sorted((w for w, _ in rows[:initial]), key=key, reverse=True) == pool
    assert [w for w, _ in rows[initial:]] == list(expand(pool[:8]))
    assert target in pool and max(scores, key=key) == emitted
    base = set(pool)
    distinct = list(scores)
    counts = [1+sum(key(w) > key(target) for w in group) for group in (base, distinct)]
    m = np.array([scores[w] for w in distinct])
    ref = np.array(scores[target])
    gap = np.array(scores[emitted])-ref
    ranks = 1+(m > ref).sum(axis=0)
    errors = [(distinct[i]^target).bit_count() for i in m.argmax(0)]
    return (len(base), len(distinct), counts, (pool[0]^target).bit_count(),
            (emitted^target).bit_count(), ranks.tolist(), errors,
            gap.round(9).tolist(), (m.max(0)-ref).round(9).tolist(),
            round(max(scores[emitted])-max(ref), 9))


def report(d):
    exe = d/'alignment604cd'
    build(exe, instrument)
    row = list(dict(cases())[f'low-{SEEDS[30126414]}'])
    row[0], row[1] = 30126424, -3
    baseline, _ = replay(d, d/'baseline', row)
    obs, log = replay(d, exe, row)
    assert obs == baseline
    _, truth, arms = obs
    for arm, native in enumerate(arms):
        groups = defaultdict(list)
        pools = {}
        trace = []
        for line in log:
            values = line.split()
            if len(values) < 3 or values[1] != str(arm):
                continue
            if values[0] == 'Align604':
                groups[int(values[2])].append((int(values[3]), tuple(map(float.fromhex, values[4:]))))
            elif values[0] == 'Ranked':
                pools[int(values[2])] = list(map(int, values[5:]))
            elif values[0] == 'Trace':
                trace.append(int(values[2]))
        assert set(groups) == set(pools) == {trace[j] for j in (3, 4, 8)}
        for j in (3, 4, 8):
            p = trace[j]
            print(arm, j, *rank(groups[p], pools[p], pack(truth, j), pack(native[-1], j)), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
