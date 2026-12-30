# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate shared label errors from disagreement on 4803416."""
from training604eh import Path, sys, np, encoded, union, grade
from joint604eg import joint, digits, coherent


def train(c, mask, labels, keep):
    pos = np.arange(40)
    weights = np.maximum(0., 9 - abs(pos[:, None] - pos))
    np.fill_diagonal(weights, 0.)
    weights[:, ~keep] = 0
    support = weights.sum(1, keepdims=True)
    if np.any(support == 0):
        raise ValueError('empty training neighborhood', np.flatnonzero(support == 0).tolist())
    gain = (weights / support) @ c[pos, :, labels]
    return (c * (mask * gain.conj())[:, :, None]).real.sum(1)


def rank(q, base):
    g = joint(q)
    words = np.union1d(base, g)
    symbols = digits((words[:, None] >> np.arange(40)) & 1)
    scores = q[np.arange(40), symbols].sum(1)
    assert np.isfinite(scores).all()
    idx = np.lexsort((-words, -scores))
    return g, words[idx], scores[idx]


def check(d, j):
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        c, u, a, b = z['corr'], z['used'], z['first'], encoded(int(z['winner']))
    with np.load(d/f'eh-4803416-{j}.npz') as z:
        base, t = z['words'], int(z['target'])
    ref = encoded(t)
    agree = a == b
    print(j, 'agree,shared wrong,first alone right,refined alone right,neither on split',
          agree.sum(), (agree & (a != ref)).sum(), (~agree & (a == ref)).sum(),
          (~agree & (b == ref)).sum(), (~agree & (a != ref) & (b != ref)).sum())
    passed = True
    for name, mask in [('original', u), ('union', union(u))]:
        np.testing.assert_allclose(train(c, mask, a, np.ones(40, bool)),
                                   coherent(c, mask, a), rtol=1e-12, atol=1e-9)
        try:
            q = train(c, mask, a, agree)
        except ValueError as e:
            print(name, str(e))
            passed = False
            continue
        g, w, scores = rank(q, base)
        margin = q[np.arange(40), ref].sum() - scores[w != t].max()
        print(name, grade(g.tolist(), t), len(w), grade(w.tolist(), t),
              'margin', margin, flush=True)
        passed &= w[0] == t and margin > 1e-9
    if not passed:
        for name, fix in [('shared', agree), ('split', ~agree)]:
            teacher = np.where(fix, ref, a)
            q = coherent(c, union(u), teacher)
            g, w, scores = rank(q, base)
            print('diagnostic', name, 'changes', (teacher != a).sum(),
                  grade(g.tolist(), t), grade(w.tolist(), t), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for j in (2, 6):
        check(Path(sys.argv[1]), j)
