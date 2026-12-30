# SPDX-License-Identifier: GPL-3.0-or-later
"""Width-limited joint digit search with delayed interleaver partners."""
from mix604eg import Path, sys, np, digits, coherent, report
from list514 import outputs


def joint(q, width=24):
    assert q.shape == (40, 4) and np.isfinite(q).all() and width > 0
    states = np.arange(64)
    pred = (states[:, None] >> 1) + np.array([0, 32])
    bits = outputs(2*pred + (states[:, None] & 1))
    cost = np.full((64, 64, width), -np.inf)
    cost[states, states, 0] = 0.
    words = np.zeros(cost.shape, dtype=np.int64)
    pending = np.zeros_like(words)
    seen = set()
    for j in range(40):
        value = cost[:, pred]
        keep = pending[:, pred]
        for k, bit in enumerate(bits):
            pos = (2*j+k)*11 % 80
            digit, side = divmod(pos, 2)
            # Arrange as [current bit, partner bit]. Book the best
            # possible completion first and settle its residual later.
            table = q[digit].reshape(2, 2)
            if side:
                table = table.T
            if digit not in seen:
                value += table.max(1)[bit][:, :, None]
                keep |= (bit << digit)[:, :, None]
                seen.add(digit)
            else:
                residual = table - table.max(0)
                value += residual[bit[:, :, None], (keep >> digit) & 1]
                seen.remove(digit)
        flat = value.reshape(64, 64, 2*width)
        idx = np.argsort(-flat, kind='stable', axis=2)[:, :, :width]
        cost = np.take_along_axis(flat, idx, axis=2)
        pending = np.take_along_axis(keep.reshape(flat.shape), idx, axis=2)
        words = np.take_along_axis(words[:, pred].reshape(flat.shape), idx, axis=2)
        words |= ((states & 1) << j)[None, :, None]
    assert not seen
    w, score = words[states, states].ravel(), cost[states, states].ravel()
    assert np.isfinite(score).all() and len(w) == len(np.unique(w))
    labels = digits((w[:, None] >> np.arange(40)) & 1)
    direct = q[np.arange(40), labels].sum(1)
    np.testing.assert_allclose(score, direct, atol=1e-9, rtol=1e-12)
    return w[np.lexsort((-w, -direct))]


def proposal(c, u, labels):
    return joint(coherent(c, u, labels))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]), proposal)
