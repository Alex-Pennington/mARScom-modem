# SPDX-License-Identifier: GPL-3.0-or-later
"""At each fresh training failure test whether competing winners survive
guarded scoring. Reuse fixed locks and innovations from order542. Include
no archived pass proposals in fresh lists. This is a block-only audit.
"""
from copy import copy
from order542 import (CASES, receiver, reference, shifted, times, draws, estimate_gains,
                      score, np, project532, patch)
from challenge539 import losses, paths


def audit(s, i, first, offset):
    z, base, band, delay, f = receiver(s, i)
    m = shifted(z, band, f, delay, 0)
    y = draws(s, i, z, first, f)[offset+1]
    models = [shifted(z, band, f, delay, j-1) for j in range(3)] + [copy(z) for _ in range(3)]
    for model in models:
        model.y = y
    t = times(m)
    x = m.bank.mean(1).sum(0).T
    leaders = []
    pools = []
    with patch.object(project532, 'paths', lambda q,n: paths(q,2)):
        for degree in (2, 4):
            rows = [project532.project(model, j%3, degree) for j,model in enumerate(models)]
            g = estimate_gains(x, y, t, t, degree)[:,1]
            pool, winner = score(m, g, y[1])
            np.testing.assert_array_equal(pool, rows[1][0])
            assert winner == rows[1][2]
            leaders.append(winner)
            pools += [r[0] for r in rows]
    words = np.unique(np.concatenate(pools))
    truth = reference(s,i)
    def errors(w):
        return int(w^truth).bit_count()
    results = []
    for model in (models[4], models[1]):
        for radius in (3,5):
            value = losses(model, words, radius)
            k = value.sum(1).argmin()
            gap = np.delete(value, k, axis=0)-value[k]
            stable = (gap.sum(1)-np.maximum(0,gap.max(1))).min()
            results.append((errors(words[k]), round(float(stable),4)))
    print(s, first+offset, 'center errors', list(map(errors, leaders)),
          'same word', leaders[0]==leaders[1], 'listed', truth in words,
          'predictor winner errors / deletion margin', results, flush=True)


if __name__ == '__main__':
    for case, offsets in [(1,[2]), (2,[6]), (3,[3,4,5])]:
        for index in offsets:
            audit(*CASES[case], index)
