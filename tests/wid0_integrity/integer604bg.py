# SPDX-License-Identifier: GPL-3.0-or-later
"""Exact start-conditional rank for dyadic soft inputs, including equal scores."""
import numpy as np
from list514 import outputs, digits


def count(bits, soft):
    assert len(bits) == 40 and len(soft) == 80 and np.isfinite(soft).all()
    if not np.any(soft):
        return 1, 1 << 34
    ratios = [float(x).as_integer_ratio() for x in soft]
    scale = max(d for _, d in ratios)
    values = [n*(scale//d) for n, d in ratios]
    # Split off low bits to keep vectorized partial costs in int64.
    # Each signed term has magnitude of remainder below unit.
    unit = 1 << max(0, sum(map(abs, values)).bit_length()-60)
    high = np.array([x//unit for x in values], dtype=np.int64)
    low = np.array([x % unit for x in values], dtype=np.int64)
    if 160*unit >= 2**62:
        raise ValueError("residual range exceeds bounded int64 splits")
    order = np.arange(80)*11 % 80
    signs = 1-2*np.array(outputs(np.arange(128)))
    branches = [v[order].reshape(40, 2)@signs for v in (high, low)]
    start = int(bits[-6:] @ (1 << np.arange(5, -1, -1)))
    code = digits(bits[None])[0]
    polarity = 1-2*np.column_stack((code//2, code % 2)).ravel()
    target, residue = [int(polarity@v) for v in (high, low)]

    def half(back):
        state = np.array([start])
        costs = [np.zeros(1, dtype=np.int64) for _ in branches]
        for i in (range(39, 19, -1) if back else range(20)):
            reg = state[:, None]+[0, 64] if back else 2*state[:, None]+[0, 1]
            state = (reg >> 1 if back else reg & 63).ravel()
            costs = [(q[:, None]+b[i, reg]).ravel() for q, b in zip(costs, branches)]
        assert np.all(np.bincount(state) == 16384)
        idx = np.lexsort((costs[0], state))
        return [q[idx].reshape(64, -1) for q in costs]

    a, r = half(False)
    b, s = half(True)
    ahead = equal = 0
    radius = 2*sum(map(int, low))//unit
    for x, u, y, v in zip(a, r, b, s):
        # A comparison can change by less than 160 high units. Inspect
        # every ambiguous pair with arbitrary-precision integers.
        stop = np.searchsorted(y, target-x+radius, side='right')
        begin = np.searchsorted(y, target-x-radius)
        if (stop-begin).sum() > 1_000_000:
            raise ValueError("too many ambiguous pairs for bounded comparison")
        ahead += int((len(y)-stop).sum())
        for i in np.flatnonzero(begin < stop):
            for j in range(begin[i], stop[i]):
                delta = (int(x[i])+int(y[j])-target)*unit+int(u[i])+int(v[j])-residue
                ahead += delta > 0
                equal += delta == 0
    assert equal >= 1
    return ahead+1, ahead+equal
