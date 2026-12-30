# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact five-step reachability with all improving edits and no beam pruning."""
from itertools import combinations

from moves604co import observe, build, kit, Path, sys, np, replay, cases, expand, chdir, TemporaryDirectory
from depth604cp import BLOCKS, eligible


def layers(start, truth, bits=40, depth=5):
    mismatch = start^truth
    distance = mismatch.bit_count()
    assert 2*depth-3 <= distance <= 2*depth
    extras = [0]
    if distance+2 <= 2*depth:
        extras.extend(1 << k for k in range(bits) if not (mismatch >> k) & 1)
    out = [set() for _ in range(depth+1)]
    subset = mismatch
    while True:
        for extra in extras:
            w = truth^subset^extra
            first = ((start^w).bit_count()+1)//2
            last = depth-((truth^w).bit_count()+1)//2
            for j in range(first, last+1):
                out[j].add(w)
        if not subset:
            return out
        subset = (subset-1) & mismatch


def paths(start, truth, q, bits=40, depth=5):
    """Track existence, with a separate flag for correction-only paths."""
    edits = [1 << i for i in range(bits)]
    edits += [x^y for x, y in combinations(edits, 2)]
    frontier = {start: True}
    shortest = direct = None
    for j, layer in enumerate(layers(start, truth, bits, depth)[1:], 1):
        new = {}
        for w, clean in frontier.items():
            for e in edits:
                v = w^e
                if v in layer and q[v] > q[w]:
                    new[v] = new.get(v, False) or (clean and not (e & ~(w^truth)))
        if not new:
            break
        if truth in new:
            shortest = shortest or j
            if new[truth]:
                direct = j
                break
        frontier = new
    return shortest, direct


def observer(f):
    observe(f)
    key = '    std::vector<int> result(channels);'
    kit.replace(f, key, r'''
    char path604[64];
    std::snprintf(path604,sizeof(path604),"query-%d-%ld",int(flat604),
                  long((block-in.start_sym)/(40*kWalshLen)));
    if(auto file604=std::fopen(path604,"r")){
        unsigned long long w;
        while(std::fscanf(file604,"%llu",&w)==1)
            std::fprintf(stderr,"BoundCQ %s %llu %a\n",path604,w,score(w));
        std::fclose(file604);
    }
''' + key)


def setup(d, seed, a, j, *, greedy=True):
    with np.load(d/f'cn-{seed}-{a}-{j}.npz') as z:
        t, pool = int(z['target']), z['pool'].tolist()
        q = dict(zip(z['ids'].tolist(), z['scores'].max(1).tolist()))
    if greedy:
        with np.load(d/f'co-{seed}-{a}-{j}.npz') as z:
            for w, v in zip(z['steps'].ravel().tolist(), z['values'].ravel().tolist()):
                assert q.setdefault(w, v) == v
    selected = {i+1: pool[i] for i in eligible(pool, t)}
    ask = {t, *selected.values()}
    for w in selected.values():
        if (w^t).bit_count() < 7:
            assert greedy and (seed, j) == (29126415, 0) and max(q[v] for v in expand([w])) <= q[w]
        else:
            ask.update(*layers(w, t))
    return selected, t, q, ask


def audit(d, exe, seed, blocks, *, row=None):
    greedy = row is None
    if row is None:
        row = dict(cases())[f'low-{seed}']
    assert row[0] == seed
    base, _ = replay(d, d/'baseline', row)
    probes = {f'query-{a}-{j}': setup(d, seed, a, j, greedy=greedy) for a in (0, 1) for j in blocks}
    with TemporaryDirectory() as tmp, chdir(tmp):
        for label, (_, _, _, ask) in probes.items():
            Path(label).write_text(''.join(f'{w}\n' for w in sorted(ask)))
        obs, log = replay(d, exe, row)
    assert obs == base
    for label, (selected, t, q, ask) in probes.items():
        rows = [s.split() for s in log if s.startswith('BoundCQ '+label+' ')]
        assert [int(x[2]) for x in rows] == sorted(ask)
        for _, _, word, score in rows:
            value = float.fromhex(score)
            assert q.setdefault(int(word), value) == value and np.isfinite(value)
        found = {}
        for rank, w in selected.items():
            if (w^t).bit_count() < 7:
                continue
            result = paths(w, t, q)
            if result[0] is not None:
                found[rank] = result
        print(seed, label, 'queries', len(ask), 'eligible', len(selected), 'reachable', found, flush=True)
        np.savez(d/f'cq-{seed}-{label}.npz', ids=list(q), scores=list(q.values()), target=t,
                 starts=list(selected.values()), ranks=list(selected))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    d = Path(sys.argv[1]).resolve()
    exe = d/'bound604cq'
    build(exe, observer)
    for seed, blocks in BLOCKS.items():
        if seed != 30126424:
            audit(d, exe, seed, blocks)
