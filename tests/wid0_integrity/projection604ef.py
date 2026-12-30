# SPDX-License-Identifier: GPL-3.0-or-later
"""Can any coherent two-tap projection win on the paired 4803416 lists?"""
from fingers604ee import read, compare, Path, sys, np


def matrices(z):
    pos = np.arange(z.shape[1])
    k = np.maximum(0., 9 - abs(pos[:, None] - pos))
    np.fill_diagonal(k, 0.)
    k /= k.sum(1, keepdims=True)
    h = z.conj().transpose(0, 2, 1) @ (k @ z)
    return (h + h.conj().transpose(0, 2, 1)) / 2


WEIGHT = -.25-.25j


def project_score(h, ratio=WEIGHT):
    v = np.array([1., ratio])
    return ((h @ v) @ v.conj()).real / np.vdot(v, v).real


def report(d):
    for j in (2, 6):
        offsets, words, cell, t, samples = read(d, j)
        h = matrices(samples)
        np.testing.assert_allclose(h.diagonal(axis1=1, axis2=2), cell.sum(1),
                                   atol=1e-9, rtol=1e-12)
        delta = h[:-1] - h[-1]
        bounds = np.linalg.eigvalsh(delta)
        assert np.isfinite(bounds).all()
        i = bounds[:, 0].argmax()
        print(j, offsets, 'dominators', (bounds[:, 0] > 1e-9).sum(),
              'best bound', bounds[i], 'errors', (int(words[i]) ^ t).bit_count())
        for v in [0, -.25j, WEIGHT, -.125-.25j, -.125-.125j, -.25-.5j, -.5j, -.5-.5j]:
            print('ratio', v, compare(project_score(delta, v)))
        scores = np.linalg.eigvalsh(h)[:, 1]
        print('largest eigenvalue', compare(scores[:-1] - scores[-1]),
              'best wrong errors', (int(words[scores[:-1].argmax()]) ^ t).bit_count())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
