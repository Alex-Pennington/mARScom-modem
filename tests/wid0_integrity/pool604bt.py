# SPDX-License-Identifier: GPL-3.0-or-later
"""Native and all-active proposals on the fixed 604bq subset. Shadow only."""
import sys
from pathlib import Path

import numpy as np

from controls604bj import rescore, best, fitted, paths
from phase604bf import features, direct
from rival604br import soft_metric
from union604ap import union


def join(a, b):
    """Return unique words and membership, retaining exact bit identity."""
    words, idx = np.unique(np.vstack((a, b)), axis=0, return_inverse=True)
    idx = idx.ravel()
    member = np.zeros((len(words), 2), dtype=bool)
    member[idx[:len(a)], 0] = True
    member[idx[len(a):], 1] = True
    return words, member


def choose(scores, member):
    take = np.flatnonzero(member)
    if not len(take) or not np.isfinite(scores[take]).all():
        raise ValueError('empty list or invalid score')
    lead = take[scores[take].argmax()]
    if (np.abs(scores[take] - scores[lead]) <= 1e-10).sum() != 1:
        raise ValueError('ambiguous leader')
    return int(lead)


def proposals(soft):
    x, y = soft.reshape(40, 2).T/2
    a, _, q = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
    np.testing.assert_allclose(q, soft_metric(a, soft), atol=1e-10)
    np.testing.assert_array_equal(a[q.argmax()], best(soft))
    return a


def cases(folder):
    expected = {(seed, level, j) for seed, level, n in [
        (30126411, 8, 3), (30126412, -3, 7), (30126412, 8, 7),
        (30126414, 8, 5)] for j in range(n)}
    assert {tuple(map(int, p.stem.split('_'))) for p in folder.glob('3012641[1-4]_*.npz')} == expected
    for key in sorted(expected):
        with np.load(folder/('%d_%d_%d.npz' % key), allow_pickle=False) as z:
            c, u, labels, t = (z[k] for k in ('c', 'u', 'labels', 't'))
            np.testing.assert_array_equal(t, z['old'])
            np.testing.assert_array_equal(z['soft'], rescore(c, u, labels))
            yield key, c, u, labels, t


def compare(c, u, labels, w):
    full = union(u)
    native, active = [rescore(c, m, labels) for m in (u, full)]
    a, b = map(proposals, (native, active))
    words, member = join(a, b)
    assert member.sum(0).tolist() == [1536, 1536]
    score = features(c, words) @ w
    selected = [choose(score, m) for m in (*member.T, member.any(1))]
    assert selected[2] in selected[:2]
    for i in set(selected):
        np.testing.assert_allclose(score[i], direct(c, words[i]) @ w, atol=1e-10)
    return words, member, selected, score, native, active


def report(folder, source):
    _, w = fitted(source)
    for key, c, u, labels, t in cases(folder):
        words, member, ids, s, native, active = compare(c, u, labels, w)
        np.testing.assert_array_equal(best(native), t)
        h = np.flatnonzero((words == t).all(1)).item()
        assert member[h, 0]
        scale = direct(c, t)[:15].mean()
        print(*key, 'mask changes', int((union(u) != u).sum()),
              'overlap', int(member.all(1).sum()),
              'truth', member[h].astype(int).tolist(),
              'errors', [int((words[i] != t).sum()) for i in ids],
              'same', ids[0] == ids[1], 'winner membership',
              member[ids[-1]].astype(int).tolist(), 'margin',
              round(float((s[ids[-1]]-s[h])/scale), 8), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
