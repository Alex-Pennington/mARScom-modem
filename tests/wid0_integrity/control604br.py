# SPDX-License-Identifier: GPL-3.0-or-later
"""Evaluate the remaining 18 native lists without selecting words by fitted rank."""
from rival604br import Path, sys, np, fitted, paths, features, rank, soft_metric


def controls(d, source):
    _, w = fitted(source)
    seen = 0
    for file in sorted(d.glob('3012641[1-4]_*.npz')):
        seed, level, j = map(int, file.stem.split('_'))
        if seed == 30126412 and j in (4, 6):
            continue
        with np.load(file, allow_pickle=False) as z:
            c, soft, t = (z[k] for k in ('c', 'soft', 't'))
        x, y = soft.reshape(40, 2).T/2
        pool, _, q = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
        np.testing.assert_allclose(q, soft_metric(pool, soft), atol=1e-10)
        ti = int(q.argmax())
        assert len(q) == 1536 and np.array_equal(pool[ti], t)
        raw = features(c, pool)
        score = raw @ w / raw[ti, :15].mean()
        print(seed, level, j, rank(score, ti), int((pool[score.argmax()] != t).sum()),
              round(float(score.max() - score[ti]), 8), flush=True)
        seen += 1
    assert seen == 18


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    controls(Path(sys.argv[1]), Path(sys.argv[2]))
