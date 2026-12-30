# SPDX-License-Identifier: GPL-3.0-or-later
"""Recompute global soft margins and suppress one neighbor at a time."""
from sparse604bu import Path, sys, np, outputs, digits, RANKS, read, scores, ranks
from rival604br import soft_metric
from best604ap import best


def terminal(soft):
    """Best score per start over all paths ending in that same state."""
    ll = soft[:, np.arange(80)*11 % 80].reshape(-1, 40, 2)
    edge = ll @ (1-2*np.array(outputs(np.arange(128))))
    states = np.arange(64)
    cost = np.full((len(soft), 64, 64), -np.inf)
    cost[:, states, states] = 0.
    for j in range(40):
        branch = edge[:, j]
        cost = np.maximum(cost[:, :, :32].repeat(2, 2) + branch[:, None, :64],
                          cost[:, :, 32:].repeat(2, 2) + branch[:, None, 64:])
    return cost[:, states, states]


def winners(t, v):
    sign = 1-2*np.stack(divmod(digits(t[None])[0], 2), axis=-1).ravel()
    target = v @ sign
    costs = terminal(v)
    tol = 1e-11*np.abs(v).sum(axis=1)
    assert np.all(costs.max(1) >= target-tol)
    assert np.all((abs(costs - target[:, None]) <= tol[:, None]).sum(1) <= 1)
    return (costs.max(1) <= target+tol) & (ranks(t, v) == 1)


def report(d):
    for seed, j in RANKS:
        for level in (-3, 8):
            c, u, t, first, ref = read(d, seed, level, j)
            v = scores(c, u, np.tile(first, (40, 1)), np.arange(40))
            hit = winners(t, v)
            full = scores(c, u, ref[None])[0]
            lead = best(full)
            np.testing.assert_allclose(terminal(full[None]).max(), soft_metric(lead[None], full)[0])
            assert bool(winners(t, full[None])[0]) == np.array_equal(lead, t)
            print(seed, j, level, 'covered', int((ranks(t, v) <= 24).sum()),
                  'wins', int(hit.sum()), 'full errors', int((lead != t).sum()), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
