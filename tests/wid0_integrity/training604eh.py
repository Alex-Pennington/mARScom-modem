# SPDX-License-Identifier: GPL-3.0-or-later
"""Joint digit lists on original masks. Separate reference-trained diagnostics."""
from joint604eg import proposal as joint
from mix604eg import np, sys, Path, encoded, proposal as bit, grade
from merge604ed import scores, union


def combine(c, u, base, groups):
    words = np.unique(np.concatenate([base, *groups]))
    values = scores(c, u, words)
    assert np.isfinite(values).all()
    idx = np.lexsort((-words, -values))
    assert values[idx[0]] - values[idx[1]] > 1e-9
    return words[idx], values[idx]


def check(d, j):
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        c, u, first, stock = z['corr'], z['used'], z['first'], int(z['winner'])
    with np.load(d/f'ed-4803416-{j}.npz') as z:
        base, t = z['words'], int(z['target'])
        assert int(z['stock']) == stock
    masks = (u, union(u))
    groups = [joint(c, m, labels) for m in masks for labels in (first, encoded(stock))]
    words, values = combine(c, u, base, groups)
    ref = scores(c, u, np.array([t]))[0]
    print(j, [grade(g.tolist(), t) for g in groups])
    print(len(words), grade(words.tolist(), t), (values > ref+1e-9).sum(),
          ref - values[words != t].max(), flush=True)
    np.savez(d/f'eh-4803416-{j}.npz', words=words, scores=values,
             groups=groups, target=t)
    if t not in words:
        for i, m in enumerate(masks):
            print('reference only', j, i,
                  [grade(f(c, m, encoded(t)).tolist(), t) for f in (bit, joint)],
                  flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for block in (2, 6):
        check(Path(sys.argv[1]), block)
