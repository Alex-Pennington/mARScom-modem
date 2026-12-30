# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed two-step shadow search on remaining failures and disjoint controls."""
from prune604db import (rank, improve, expand, pack, replay, cases, Path, np, sys,
                        TemporaryDirectory, chdir)
from dynamic604cg import case
from novel604cy import original, novel, listing, rescore, union
from regenerate604cw import lists
from labels604ao import parse

CONTROLS = 30126424


def query(d, base, row, data, requests):
    with TemporaryDirectory() as tmp, chdir(tmp):
        for (j, a), words in requests.items():
            Path(f'query-{a}-{j}').write_text(''.join(f'{w}\n' for w in words))
        obs, log = replay(d, d/'score604cz', row)
    assert base == obs
    groups = {}
    for line in log:
        if line.startswith('BoundCQ '):
            _, label, w, v = line.split()
            groups.setdefault(label, []).append((int(w), float.fromhex(v)))
    for (j, a), words in requests.items():
        rows = groups[f'query-{a}-{j}']
        assert [w for w, _ in rows] == words
        q = data[j, a][0]
        for w, v in rows:
            assert np.isfinite(v) and q.setdefault(w, v) == v


def prepare(d, extra, base, training, seed, j, a):
    with np.load(d/f'cn-{seed}-{a}-{j}.npz') as z:
        seen, t, win = original(z), int(z['target']), int(z['winner'])
        q = dict(zip(z['ids'].tolist(), z['scores'].max(1).tolist(), strict=True))
        refined = int(z['ids'][1536])
    assert pack(base[1], j) == t and pack(base[2][a][-1], j) == win
    assert rank(seen, q)[0] == win
    if seed == CONTROLS:
        c, u, first, _ = parse(training, a, j)
        old, left = lists(c, u, first)
        assert old[0] == refined
        right = listing(rescore(c, union(u), first))[0].tolist()
        added = novel(left, right, set(old) | seen)
    else:
        with np.load(extra/f'cz-{seed}-{j}-{a}.npz') as z:
            assert t == int(z['target']) and win == int(z['winner'])
            added = z['ordered'].tolist()
            for w, v in zip(z['ids'].tolist(), z['scores'].tolist(), strict=True):
                assert q.setdefault(w, v) == v
    assert len(added) == len(set(added)) == 64 and seen.isdisjoint(added)
    return q, added, win, t


def run(d, extra, source, seed, blocks):
    row = case(seed) if seed == CONTROLS else dict(cases())[f'low-{seed}']
    base, _ = replay(d, d/'baseline', row)
    training = None
    if seed == CONTROLS:
        obs, training = replay(d, source/'training', row)
        assert base == obs
    data = {(j, a): prepare(d, extra, base, training, seed, j, a)
            for j in blocks for a in (0, 1)}
    if seed == CONTROLS:
        query(d, base, row, data, {k: added+[win] for k, (_, added, win, _) in data.items()})
    starts = {k: rank(added, q) for k, (q, added, _, _) in data.items()}
    front = {k: v[:32] for k, v in starts.items()}
    best = {k: rank([win, *starts[k]], q)[0] for k, (q, _, win, _) in data.items()}
    for stage in (1, 2):
        requests = {k: sorted((set(expand(front[k]))-q.keys()) | {win})
                    for k, (q, _, win, _) in data.items()}
        query(d, base, row, data, requests)
        for k, (q, _, win, t) in data.items():
            order, _ = improve(front[k], q)
            front[k] = order[:8]
            best[k] = rank([best[k], *order], q)[0]
            if stage == 2:
                j, a = k
                print(seed, j, a, (win^t).bit_count(), (best[k]^t).bit_count(),
                      win == best[k], round(q[best[k]]-q[win], 9), flush=True)
                np.savez(extra/f'dc-{seed}-{j}-{a}.npz', ids=list(q), scores=list(q.values()),
                         starts=starts[k], winner=win, target=t, after=best[k])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    folders = [Path(x).resolve() for x in sys.argv[1:]]
    for seed, blocks in [(29126415, [0, 4]), (29126412, [3]), (29126416, [2]),
                         (CONTROLS, [3, 4, 8])]:
        run(*folders, seed, blocks)
