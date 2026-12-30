# SPDX-License-Identifier: GPL-3.0-or-later
"""Bound how much common 20 ms reweighting would be necessary on frozen visits."""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog


def ceiling(delta):
    """Bound min(w)/max(w) for truth to win at this timing, including ties."""
    n, k = delta.shape
    # max floor with rival-minus-truth dot w <= 0, floor <= w <= 1.
    r = linprog(np.r_[np.zeros(k), -1],
                np.vstack((np.c_[delta, np.zeros(n)], np.c_[-np.eye(k), np.ones(k)])),
                np.zeros(n+k), bounds=(0, 1))
    assert r.success
    # Independent arithmetic check. Any nonnegative mixture of rival
    # differences has nonpositive dot product with a winning w.
    coeff = np.maximum(-r.ineqlin.marginals[:n], 0.)
    d = coeff @ delta
    positive = d.clip(min=0).sum()
    if positive == 0:
        assert r.x[-1] > 1-1e-8
        return 1., r.x[:-1]
    bound = -d.clip(max=0).sum()/positive
    assert abs(bound-r.x[-1]) < 1e-7
    return bound, r.x[:-1]


def compare(m, e, i, w):
    assert len(w) == len(e) and np.all(w >= 0) and np.any(w > 0)
    scores = ((m.transpose(0, 2, 1) @ w)/(e.T @ w)).max(1)
    return 1+int((scores > scores[i]).sum()), scores[i]-np.delete(scores, i).max()


def arrays(path):
    with np.load(path) as a:
        i, = np.flatnonzero(a['ids'] == a['target'])
        return a['mat'], a['energy'], i


def report(d):
    for arm in (0, 1):
        data = {j: arrays(d/f'interval604ce-{arm}-{j}.npz') for j in (3, 4, 8)}
        m, e, i = data[8]
        delta = np.delete(m-m[i], i, axis=0)
        bounds = [ceiling(x) for x in delta.transpose(2, 0, 1)]
        print('arm', arm, 'ceilings', [float(b) for b, _ in bounds])
        j = int(np.argmax([b for b, _ in bounds]))
        # Seek a strictly winning witness just below the necessary bound.
        floor = bounds[j][0]-1e-4
        r = linprog(np.r_[np.zeros(len(e)), -1], np.c_[delta[:, :, j], np.ones(len(delta))],
                    np.zeros(len(delta)), bounds=[(floor, 1)]*len(e)+[(None, None)])
        assert r.success and r.x[-1] > 0
        w = r.x[:-1]
        for block, (mat, energy, idx) in data.items():
            power = energy.mean(axis=1)
            for label, weights in [('uniform', np.ones(len(e))), ('power', power),
                                   ('inverse', 1/power), ('oracle', w)]:
                rank, margin = compare(mat, energy, idx, weights)
                print(block, label, rank, 'margin', round(float(margin), 9))
                if label == 'oracle':
                    assert margin > 1e-10


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
