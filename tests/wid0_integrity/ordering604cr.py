# SPDX-License-Identifier: GPL-3.0-or-later
"""Test alternative start scores against the exact five-step reachability set."""
from bound604cq import np, Path, sys, paths, eligible, expand, BLOCKS
from digit604bv import read, best, coherent, project, digits, rescore, soft_metric


def alternative(source, seed, j, a, t, refined, words):
    c, u, bits, first, _ = read(source, seed, -3, j, a)
    np.testing.assert_array_equal(bits, (t >> np.arange(40)) & 1)
    second = best(rescore(c, u, first))
    np.testing.assert_array_equal(second, (refined >> np.arange(40)) & 1)
    values = (words[:, None] >> np.arange(40)) & 1
    encoded = digits(values)
    cols = []
    for labels in (first, digits(second[None])[0]):
        m = coherent(c, u, labels)
        soft = rescore(c, u, labels)
        np.testing.assert_allclose(project(m), soft, rtol=0, atol=1e-10)
        cols.extend([m[np.arange(40), encoded].sum(1), soft_metric(values, soft)])
    return np.column_stack(cols)


def metrics(matrix, i):
    assert np.isfinite(matrix).all()
    gap = matrix-matrix[i]
    stronger = np.all(gap > 1e-10, axis=1)
    return (gap >= -1e-10).sum(0), int(stronger.sum())


def data(d, source):
    for seed, blocks in BLOCKS.items():
        if seed == 30126424:
            continue
        for j in blocks:
            for a in (0, 1):
                with np.load(d/f'cn-{seed}-{a}-{j}.npz') as z:
                    pool, t = z['pool'], int(z['target'])
                    ids = z['ids']
                    np.testing.assert_array_equal(np.sort(pool), np.sort(ids[:1537]))
                    refined = int(ids[1536])
                    raw = dict(zip(ids.tolist(), z['scores']))
                with np.load(d/f'cq-{seed}-query-{a}-{j}.npz') as z:
                    q = dict(zip(z['ids'].tolist(), z['scores'].tolist()))
                    assert int(z['target']) == t
                words = np.unique(pool)
                native = np.array([raw[w] for w in words])
                extra = alternative(source, seed, j, a, t, refined, words)
                full = np.column_stack((native, extra))
                for i in eligible(pool, t):
                    w = int(pool[i])
                    if (w^t).bit_count() < 7:
                        assert max(q[v] for v in expand([w])) <= q[w]
                    elif paths(w, t, q)[0] is not None:
                        yield seed, j, a, i+1, full, int(np.searchsorted(words, w))


def report(d, source):
    count = 0
    for seed, j, a, rank, full, i in data(d, source):
        scores, dominant = metrics(full, i)
        print(seed, j, a, rank, scores[3:].tolist(), dominant, flush=True)
        count += 1
    assert count == 12


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
