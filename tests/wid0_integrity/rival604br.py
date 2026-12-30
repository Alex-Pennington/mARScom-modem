# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare a fixed high-SNR rival at both levels, with native and fitted ranks."""
import sys
from pathlib import Path

import numpy as np

from fresh604bq import fitted, paths
from phase604bf import digits, direct, features


def soft_metric(words, soft):
    d = digits(words)
    bits = np.stack((d >> 1, d & 1), axis=2).reshape(-1, 80)
    return (1 - 2*bits) @ soft


def rank(scores, idx):
    return 1 + int((scores > scores[idx] + 1e-10).sum())


def report(folder, source):
    _, w = fitted(source)
    active = np.flatnonzero(w)
    print('terms', active.tolist())
    for j in (4, 6):
        for level in (8, -3):
            with np.load(folder/f'30126412_{level}_{j}.npz', allow_pickle=False) as z:
                c, soft, t = (z[k] for k in ('c', 'soft', 't'))
            x, y = soft.reshape(40, 2).T/2
            pool, _, q = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
            np.testing.assert_allclose(q, soft_metric(pool, soft), atol=1e-10)
            assert len(q) == 1536 and np.array_equal(t, pool[q.argmax()])
            raw = features(c, pool)
            if level == 8:
                truth = t.copy()
                wrong = (pool != t).any(1)
                scores = np.where(wrong, raw @ w, -np.inf)
                assert (scores == scores.max()).sum() == 1
                rival = pool[scores.argmax()].copy()
            np.testing.assert_array_equal(t, truth)
            present = (pool == rival).all(1).any()
            if not present:
                pool = np.vstack((pool, rival))
                raw = features(c, pool)
            ti, ri = [int(np.flatnonzero((pool == v).all(1)).item()) for v in (t, rival)]
            ref, alt = direct(c, t), direct(c, rival)
            np.testing.assert_allclose(raw[[ti, ri]], [ref, alt], atol=1e-10)
            scale = ref[:15].mean()
            terms = (alt-ref)*w/scale
            phase = raw @ w/scale
            np.testing.assert_allclose(terms.sum(), phase[ri]-phase[ti], atol=1e-10)
            native = soft_metric(pool, soft)
            print(j, level, 'errors', int((t != rival).sum()), 'present', bool(present))
            for name, values in [('native', native), ('fit', phase)]:
                print(name, rank(values, ti), rank(values, ri), round(float(values[ri]-values[ti]), 8))
            print('parts', terms[active].round(8).tolist())
            # Exploratory sensitivity on the unaugmented native list only.
            for drop in [[int(k)] for k in active] + [[22, 26]]:
                trial = w.copy()
                trial[drop] = 0
                reranked = raw[:1536] @ trial/scale
                lead = int(reranked.argmax())
                print('drop', drop, rank(reranked, ti), int((pool[lead] != t).sum()),
                      round(float(reranked[lead]-reranked[ti]), 8))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), Path(sys.argv[2]))
