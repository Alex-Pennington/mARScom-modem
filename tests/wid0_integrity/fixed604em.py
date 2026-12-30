# SPDX-License-Identifier: GPL-3.0-or-later
"""Do the leading words confirm themselves under one frozen retraining step?"""
from laglist604el import Path, sys, np, train, encoded, grade, joint, eligible


def components(c, labels):
    pieces = np.stack([train(c * keep[None, :, None], labels)
                       for keep in np.eye(2)])
    np.testing.assert_allclose(pieces.sum(0), train(c, labels), atol=1e-9, rtol=1e-12)
    return pieces


def evaluate(q, word):
    return q[:, np.arange(40), encoded(int(word))].sum(1)


def check(d, j):
    with np.load(d/f'dy-4803416-{j}.npz') as z:
        u = z['used']
        assert eligible(u)
        c = z['corr'][:, u.any(0), :]
    with np.load(d/f'el-4803416-{j}.npz') as z:
        words, scores, t = z['words'], z['scores'], int(z['target'])
    assert np.all(np.diff(scores[:3]) < -1e-9)
    for idx, w in enumerate(words[:2]):
        word = int(w)
        q = components(c, encoded(word))
        g = joint(q.sum(0))
        self_score = evaluate(q, word)
        np.testing.assert_allclose(self_score.sum(), scores[idx], atol=1e-9, rtol=1e-12)
        lead = (evaluate(q, g[0])-evaluate(q, g[1])).sum()
        assert lead > 1e-9
        print(j, idx+1, 'errors', (word^t).bit_count(), 'self rank',
              g.tolist().index(word)+1 if word in g else None,
              'leader/nearest/rank', grade(g.tolist(), t), 'lead', lead)
        if word != t and word == g[0]:
            print('wrong minus reference by tap', self_score - evaluate(q, t))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for j in (2, 6):
        check(Path(sys.argv[1]), j)
