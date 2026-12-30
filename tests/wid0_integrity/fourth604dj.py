# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint fourth-ranked archived controls for the blind delay test."""
from blind604di import (Path, sys, choose, np, pack, replay, patch, fragment604ac,
                         arguments, CALLS)
from repair604ar import image, MANIFEST, json, score, sha256


def cells(root):
    files = image(root, MANIFEST)
    for order, arch in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if (order == 1 or r[0][0] >= 4900016) and len(r[1]) % 10 == 0
                and r[2][0][3] == len(r[1])*4 and r[2][0][6] > 0]
        for level in (-5, -3):
            for label in ('EEE', 'WWW'):
                group = [r for r in rows if r[0][1] == level and score(r) == label]
                group.sort(key=lambda r: sha256(f'604ar-{r[0][0]}'.encode()).digest())
                yield order, level, label, group


def roster(root, position=4):
    assert position >= 4
    previous, selected = set(CALLS), []
    for order, level, label, group in cells(root):
        previous.update(r[0][0] for r in group[:position-1])
        if len(group) < position:
            print('skip', order, level, label, len(group), flush=True)
        else:
            selected.append((order, group[position-1]))
    ids = {r[0][0] for _, r in selected}
    assert len(ids) == len(selected) and ids.isdisjoint(previous)
    return selected


def decide(incoming, winner, margin):
    assert np.isfinite(margin)
    return incoming if margin < -1e-10 else winner


def audit(d, order, record):
    t, truth, records = record
    seed, row = t[0], (t, order)
    with patch.object(fragment604ac, 'args', arguments):
        base, _ = replay(d, d/'baseline', row)
        obs, log = replay(d, d/'blind604di', row)
    assert obs == base and truth == obs[1]
    stock = records[0]
    assert list(obs[2][0]) == stock[:5]+stock[-1:]
    rows = [s.split() for s in log if s.startswith('BlindDI ')]
    assert len(rows) == stock[5] == len({s[1] for s in rows})
    out = []
    for s in rows:
        j, delay, initial, win = map(int, s[1:5])
        if 10*(j+1) > len(truth):
            out.append((j, 'marker' if j*10 >= len(truth) else 'partial'))
            continue
        assert win == pack(stock[-1], j)
        if initial == win:
            out.append((j, 'same'))
            continue
        q = np.array(list(map(float.fromhex, s[5:]))).reshape(-1, 2)
        lags, margin = choose(q)
        word = decide(initial, win, margin)
        target = pack(truth, j)
        out.append((j, delay, lags, round(margin, 9),
                    [(v^target).bit_count() for v in (initial, win, word)]))
        np.savez(d/f'dj-{seed}-{j}.npz', scores=q, initial=initial, winner=win, target=target)
    print(seed, t[1], score(record), len(rows), out, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    for order, record in roster(root):
        audit(d, order, record)
