# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint warning challenge on stock calls that never enter recovery."""
from fourth604dj import image, MANIFEST, json, score, sha256
from warning604dx import (np, Path, sys, compare, word, best, warnings, pack)
from archive604de import parse, replay, fragment604ac, patch, arguments

SEEDS = (4803416, 4806642, 4800705, 4806375, 4903733, 4909079, 4902175, 4901357)


def roster(root, levels=(-5, -3), expected=SEEDS):
    files = image(root, MANIFEST)
    selected = []
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order == 1 or r[0][0] >= 4900016) and len(r[1]) % 10 == 0
                and r[2][0][3] == len(r[1])*4 and r[2][0][5] == 0 and r[0][4] == .5]
        for level in levels:
            for label in ('WWW', 'EEE'):
                group = [r for r in rows if r[0][1] == level and score(r) == label]
                r = min(group, key=lambda x: sha256(f'604dy-{x[0][0]}'.encode()).digest())
                selected.append((order, r))
    assert tuple(r[0][0] for _, r in selected) == expected
    return selected


def audit(d, order, record):
    t, truth, arms = record
    seed, row = t[0], (t, order)
    obs, log = replay(d, d/'archive604de', row)
    assert obs[1] == truth and list(obs[2][0]) == arms[0][:5]+arms[0][-1:]
    assert obs[2][0][:3] == (1,1,1) and not any(s.startswith('Ranked 0 ') for s in log)
    trace = [s.split() for s in log if s.startswith('Trace 0 ')]
    assert len(trace) == arms[0][4]
    rows = []
    for j in range(len(truth)//10):
        c, used, labels, soft = parse(log, 0, j)
        a, b, delta = compare(c, used, labels, soft)
        first, mid, stock = map(int, trace[j][-3:])
        assert word(best(soft)) == mid == stock == pack(arms[0][-1], j)
        x, y = word(a), word(b)
        flags = warnings(x, y, stock)
        ref = pack(truth, j)
        errors = [(v^ref).bit_count() for v in (first, stock, x, y)]
        rows.append((errors[1] != 0, *flags))
        if errors[1] or flags[0]:
            print(seed, j, errors, (x^y).bit_count(), flags)
        np.savez(d/f'dy-{seed}-{j}.npz', corr=c, used=used, first=labels, soft=soft,
                 target=ref, initial=first, refined=mid, winner=stock)
    result = np.array(rows, dtype=bool)
    assert bool(result[:,0].any()) == (score(record) == 'WWW')
    print('words', seed, len(rows), result.sum(0).tolist(), flush=True)
    return result


def counts(x):
    truth = x[:,0]
    return [(int(truth.sum()), int((truth & flag).sum()),
             int((~truth).sum()), int((~truth & flag).sum())) for flag in x[:,1:].T]


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    with patch.object(fragment604ac, 'args', arguments):
        results = [audit(d, o, r) for o, r in roster(root)]
    print('payload', counts(np.vstack(results)))
    print('message', counts(np.array([x.any(0) for x in results])))
