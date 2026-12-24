# SPDX-License-Identifier: GPL-3.0-or-later
"""Estimate a direct-path response on known preamble samples only."""
from copy import copy
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from fold527 import targets, controls, candidates, read, profile
from route526 import fit524, choose

radius = 4  # half-chip samples
width = 2 * radius + 1


def estimate(seed):
    delay, _, chips, frames = fit524.read(seed)
    k, nominal, _ = fit524.basis(chips, delay)
    frame = frames[0, k[::2]]
    pulse = nominal[0, 4, ::2, 0]
    design = sliding_window_view(pulse, width)
    obs = frame[radius:-radius]
    # Keep each template response well conditioned, even with correlated columns.
    def fit(train):
        X = design[train]
        G = X.conj().T @ X
        return np.linalg.solve(G + .001 * np.trace(G).real / width * np.eye(width),
                               X.conj().T @ obs[train])

    indices = np.arange(len(obs))
    differences = []
    for test in np.array_split(indices, 4):
        train = (indices < test[0] - 32) | (indices > test[-1] + 32)
        beta = fit(train)
        x = design[:, radius]
        gain = np.vdot(x[train], obs[train]) / np.vdot(x[train], x[train])
        baseline = obs[test] - x[test] * gain
        filtered = obs[test] - design[test] @ beta
        differences.append((abs(baseline)**2 - abs(filtered)**2).sum())
    return fit(indices), np.array(differences) / np.vdot(obs, obs).real


def transform(z, beta):
    q = copy(z)
    q.y = z.y[:, radius:-radius]
    q.start = z.start + radius
    q.bank = sliding_window_view(z.bank, width, axis=-1) @ beta
    return q


def inspect(seed, block):
    z = read(seed, block)
    kernel, delta = estimate(seed)
    q = transform(z, kernel)
    identity = transform(z, np.eye(width)[radius])
    np.testing.assert_array_equal(identity.bank, z.bank[..., radius:-radius])
    lists, words, _, pos = candidates(q)
    plain = profile(identity, words, identity.y[1:2])[0]
    unfiltered = int(words[plain.argmax()])
    leaders = lists[1, :, 0]
    assert words[pos] in leaders
    # Verify both best words by direct convolution on the summed waveform.
    from audit525 import matrix
    for word in (words[0], words[pos]):
        np.testing.assert_allclose(matrix(q, word)[:, 0],
            np.convolve(matrix(z, word)[:, 0], kernel[::-1], 'valid'), atol=1e-11, rtol=0)
    truth = np.flatnonzero(words == z.truth)
    print(seed, block, choose(seed)[0], 'preamble gain x1000', np.round(1000 * delta, 2),
          'rank true, leader', int(truth[0]) + 1 if len(truth) else None, pos + 1,
          'stock, trimmed nominal, fitted, leader errors',
          [(int(w) ^ z.truth).bit_count() for w in (z.stock, unfiltered, words[0], words[pos])], flush=True)


if __name__ == '__main__':
    for case in targets + controls:
        inspect(*case)
