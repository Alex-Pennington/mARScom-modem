# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed coherent projection before proposal generation on the discovery pair."""
from projection604ef import WEIGHT, np, sys, Path, project_score, matrices
from neighbor604eb import digits, encoded, predict, rescore, listing, scaled
from digit604bv import coherent, project
from diversity604ea import grade


def mix(c, u):
    active = np.flatnonzero(u.any(0))
    assert len(active) == 2 and active[-1] == 7
    v = np.array([1., WEIGHT]) / np.hypot(1, abs(WEIGHT))
    return (v @ c[:, active, :])[:, None, :], np.ones((40, 1), bool)


def proposal(c, u, labels):
    q = coherent(c, u, labels)
    soft = rescore(c, u, labels)
    np.testing.assert_allclose(project(q), soft, atol=1e-10, rtol=1e-12)
    return listing(scaled(soft))[0]


def select(c, u, first, stock, base, generate=proposal):
    x, m = mix(c, u)
    groups = [generate(x, m, train) for train in (first, encoded(stock))]
    words = np.unique(np.concatenate([base, *groups]))
    labels = digits((words[:, None] >> np.arange(40)) & 1)
    scores = predict(x, m, labels)
    active = c[:, u.any(0), :].transpose(0, 2, 1)[np.arange(40), labels]
    np.testing.assert_allclose(scores, project_score(matrices(active)),
                               atol=1e-9, rtol=1e-12)
    order = np.lexsort((-words, -scores))
    assert np.isfinite(scores).all() and scores[order[0]] > scores[order[1]] + 1e-9
    return groups, words[order], scores[order]


def report(d, generate=proposal):
    for j in (2, 6):
        with np.load(d/f'dy-4803416-{j}.npz') as z:
            c, u, first, stock = z['corr'], z['used'], z['first'], int(z['winner'])
        with np.load(d/f'ed-4803416-{j}.npz') as z:
            assert stock == int(z['stock'])
            groups, words, scores = select(c, u, first, stock, z['words'], generate)
            target = int(z['target'])
        x, m = mix(c, u)
        ref = predict(x, m, encoded(target)[None])[0]
        print(j, [grade(g.tolist(), target) for g in groups], len(words),
              grade(words.tolist(), target), 'vs wrong', ref-scores[words != target].max(),
              flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
