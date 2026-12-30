# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress the frozen split lag witness with expanded and regenerated proposals."""
from lagtransfer604ek import WEIGHTS, eligible, np, sys, Path, parts, digits
from mix604eg import mix, proposal as bit, encoded, grade
from joint604eg import proposal as digit, joint


def train(c, labels):
    assert c.shape == (40, 2, 4)
    pos = np.arange(40)
    delta = abs(pos[:, None] - pos)
    k = np.maximum(0., 9-delta)
    np.fill_diagonal(k, 0.)
    k /= k.sum(1, keepdims=True)
    scale = np.vstack((np.zeros(2), WEIGHTS))[delta.clip(max=8)]
    z = c[pos, :, labels]
    gain = np.einsum('ij,ijf,jf->if', k, scale, z)
    q = (c*gain.conj()[:, :, None]).real.sum(1)
    np.testing.assert_allclose(q[pos, labels].sum(), (parts(z[None])*WEIGHTS).sum(),
                               atol=1e-9, rtol=1e-12)
    return q


def rank(c, words):
    labels = digits((words[:, None] >> np.arange(40)) & 1)
    z = c.transpose(0, 2, 1)[np.arange(40), labels]
    scores = (parts(z)*WEIGHTS).sum((1, 2))
    assert np.isfinite(scores).all()
    order = np.lexsort((-words, -scores))
    assert scores[order[0]] - scores[order[1]] > 1e-9
    return words[order], scores[order]


def check(d, j):
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        c, u = z['corr'], z['used']
        labels = (z['first'], encoded(int(z['winner'])))
        assert eligible(u)
    with np.load(d/f'eh-4803416-{j}.npz') as z:
        base = z['words']
    x, m = mix(c, u)
    phase = [f(x, m, a) for f in (bit, digit) for a in labels]
    expanded = np.unique(np.concatenate([base, *phase]))
    taps = c[:, u.any(0), :]
    groups = [joint(train(taps, a)) for a in labels]
    pool = np.unique(np.concatenate([expanded, *groups]))
    old, before = rank(taps, expanded)
    words, scores = rank(taps, pool)
    with np.load(d/f'eh-4803416-{j}.npz') as z:
        t = int(z['target'])
    ref = rank(taps, np.array([t, int(words[words != t][0])]))[1]
    margin = train(taps, encoded(t))[np.arange(40), encoded(t)].sum()
    np.testing.assert_allclose(ref, sorted([margin, scores[words != t][0]], reverse=True),
                               atol=1e-9, rtol=1e-12)
    for name, w, s in [('phase', old, before), ('plus split', words, scores)]:
        print(j, name, len(w), grade(w.tolist(), t), margin-s[w != t].max(),
              int((s > margin+1e-9).sum()), flush=True)
    print('split lists', [grade(g.tolist(), t) for g in groups])
    print('leader ranks', [g.tolist().index(words[0])+1 if words[0] in g else None for g in groups])
    np.savez(d/f'el-4803416-{j}.npz', words=words, scores=scores, target=t, groups=groups)
    if words[0] != t:
        print('reference training only', grade(joint(train(taps, encoded(t))).tolist(), t))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for j in (2, 6):
        check(Path(sys.argv[1]), j)
