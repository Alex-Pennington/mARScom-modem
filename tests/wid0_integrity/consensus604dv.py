# SPDX-License-Identifier: GPL-3.0-or-later
"""Falsification of fixed-score agreement on disjoint changed calls."""
from grid604dr import (observer, kit, build, Path, sys, np, order_words, GRID, choose,
                       TemporaryDirectory, chdir, patch, fragment604ac, arguments, replay, pack)
from reach604dq import prepare, union
from family604dt import normalize, digits, coherent, project, soft_metric, rescore
from short604dk import cells, select
from coupled604dn import UNSEEN


def observe(f):
    observer(f)
    key = '            pool.push_back(initial);'
    kit.replace(f, key, r'''
            for(auto w:pool)
                std::fprintf(stderr,"NativeDV %ld %llu %a\n",
                             j,(unsigned long long)w,score(w));
''' + key)


def roster(root):
    groups = list(cells(root))
    exclude = set(UNSEEN) | {r[0][0] for _, r in select(groups)}
    selected = []
    for order, _, label, rows in groups:
        pool = [r for r in rows[4:] if r[0][0] not in exclude
                and r[2][0][6]-r[2][0][7] == 1]
        if label == 'WWW':
            pool = [r for r in pool if r[0][4] == .5][:1]
        selected.extend((order, r) for r in pool)
    assert {r[0][0] for _, r in selected} == {4806972,4801523,4903903,4802507,4805598}
    return selected


def columns(words, native, pair, c, used, first, initial):
    bits = (np.array(words)[:, None] >> np.arange(40)) & 1
    encoded = digits(bits)
    refined = digits(((initial >> np.arange(40)) & 1)[None])[0]
    cols = [np.array([native[w] for w in words]), np.array([max(pair[w]) for w in words])]
    for mask in (used, union(used)):
        for labels in (first, refined):
            m = coherent(c, mask, labels)
            soft = rescore(c, mask, labels)
            np.testing.assert_allclose(project(m), soft, atol=1e-10, rtol=0)
            cols.extend((m[np.arange(40), encoded].sum(1), soft_metric(bits, soft)))
    return normalize(np.column_stack(cols))


def decide(words, scores, winner):
    assert len(words) == len(set(words)) and winner in words
    assert scores.shape == (len(words), 10) and np.isfinite(scores).all()
    leaders, margins = [], []
    for v in ((scores[:, 1]+scores[:, 2:].mean(1))/2, scores.mean(1)):
        i, j = np.argsort(-v, kind='stable')[:2]
        leaders.append(words[i])
        margins.append(float(v[i]-v[j]))
    take = leaders[0] == leaders[1] and min(margins) > 1e-8
    return leaders, margins, leaders[0] if take else winner


def audit(d, exe, order, record):
    t, truth, arms = record
    row, seed = (t, order), t[0]
    base, log = replay(d, d/'archive604de', row)
    assert base[1] == truth and list(base[2][0]) == arms[0][:5]+arms[0][-1:]
    trace = [x.split()[2] for x in log if x.startswith('Trace 0 ')]
    calls = [x.split() for x in log if x.startswith('Ranked 0 ')]
    assert len(calls) == arms[0][5]
    change, = [s for s in calls if s[3] != s[4]]
    j = trace.index(change[2])
    if (j+1)*10 > len(truth):
        print(seed, j, 'marker', flush=True)
        return
    native, _, _, pool, winner, c, used, first = prepare(log, j)
    with TemporaryDirectory() as folder, chdir(folder):
        Path(f'union-{j}').write_text(''.join(f'{w}\n' for w in pool))
        obs, lines = replay(d, exe, row)
    assert obs == base
    line, = [s.split() for s in lines if s.startswith(f'BlindDI {j} ')]
    a, b = map(int, line[3:5])
    assert a == int(change[3]) and b == winner == pack(arms[0][-1], j)
    grid = np.array(list(map(float.fromhex, line[5:]))).reshape(48, 2)
    lag = abs(choose(grid)[0][0])
    rows = [s.split() for s in lines if s.startswith(f'NativeDV {j} ')]
    assert [int(s[2]) for s in rows] == pool
    for _, _, w, score in rows:
        assert native.setdefault(int(w), float.fromhex(score)) == float.fromhex(score)
    rows = [s.split() for s in lines if s.startswith(f'ListDR {j} ')]
    assert [(int(s[2]), int(s[3])) for s in rows] == [
        (l, w) for l in (-lag, lag) for w in pool+[a,b]]
    values = np.array([float.fromhex(s[4]) for s in rows]).reshape(2,-1).T
    np.testing.assert_allclose(values[-2:].T, grid[abs(GRID)==lag], atol=1e-12, rtol=0)
    words, q = order_words(pool+[a,b], values)
    scores = columns(words, native, q, c, used, first, a)
    leaders, margins, out = decide(words, scores, b)
    ref = pack(truth, j)
    total = (int(truth,16)^int(arms[0][-1],16)).bit_count()
    errors = [(w^ref).bit_count() for w in (a,b,*leaders,out)]
    print(seed, j, 'ref', ref in words, errors, np.round(margins,9).tolist(),
          'agree', leaders[0] == leaders[1], 'switch', out != b,
          'total', total, total-errors[1]+errors[-1], flush=True)
    np.savez(d/f'dv-{seed}-{j}.npz', words=words, scores=scores, target=ref,
             initial=a, winner=b, grid=grid, total=total)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root, d = (Path(x).resolve() for x in sys.argv[1:])
    exe = d/'consensus604dv'
    build(exe, observe)
    with patch.object(fragment604ac, 'args', arguments):
        for order, record in roster(root):
            audit(d, exe, order, record)
