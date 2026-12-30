# SPDX-License-Identifier: GPL-3.0-or-later
"""Check complementary half masks against every single-digit deviation."""
from bound604bm import np, Path, sys, cached, digits, effects
from neighbors604bl import gains
from visible604bl import generator, rank


def feasible(base, parts, radius, tol=1e-8):
    """Keep suffix states with bit k indicating a reachable weight k."""
    n = len(base)
    assert n % 2 == 0 and n <= 60 and 0 < radius <= 8
    assert parts.shape == (*base.shape, n)
    rows, cols = np.indices((n, n))
    assert not np.any(parts.transpose(0, 2, 1)[(abs(rows-cols) > radius) | (rows == cols)])
    size = 1 << (2*radius)
    words = np.arange(2*size)
    offsets = np.arange(-radius, radius+1)
    # Last bit is the newest position. Zero padding adds no score.
    same = (((words[:, None] >> (radius-offsets)) ^ (words[:, None] >> radius)) & 1) == 0
    same = same.astype(float)
    state = np.zeros(size, dtype=np.uint64)
    state[0] = 1
    history = []
    padded = np.pad(parts, ((0,0), (0,0), (radius,radius)))
    for j in range(n+radius):
        nxt = np.zeros(2*size, dtype=np.uint64)
        nxt[::2] = state
        if j < n:
            nxt[1::2] = state << 1
        if j >= radius:
            i = j-radius
            d = base[i]+same@padded[i, :, i:i+2*radius+1].T
            # Permit uncertain comparisons. Infeasibility still rules out
            # every mask that could satisfy the nonpositive constraints.
            nxt[d.max(1) > tol] = 0
        history.append(nxt)
        state = nxt[:size] | nxt[size:]
        if not state.any():
            return None
    k = n//2
    ends = np.flatnonzero((state >> k) & 1)
    if not len(ends):
        return None
    suffix = int(ends[0])
    bits = []
    for nxt in reversed(history):
        path = suffix if int(nxt[suffix]) & (1 << k) else suffix+size
        assert int(nxt[path]) & (1 << k)
        bits.append(path & 1)
        k -= path & 1
        suffix = path >> 1
    mask = np.array(bits[::-1][:n], bool)
    assert k == suffix == 0 and mask.sum() == n//2
    return mask


def report(folder):
    g = generator()
    for s, j, level, c, w, a, b, t in cached(folder):
        labels = digits(t[None])[0]
        rows = [[effects(c, w, labels, i, d) for d in range(4) if d != old]
                for i, old in enumerate(labels)]
        base = np.array([[v for v, _ in row] for row in rows])
        parts = np.array([[z for _, z in row] for row in rows])
        keep = feasible(base, parts, 8)
        if keep is None:
            print(s, j, level, 'excluded', flush=True)
            continue
        margins = []
        for m in (keep, ~keep):
            d = gains(c, w, labels, m)
            ix = (labels[:, None] != np.arange(4)) & m[:, None]
            q = d[ix].reshape(20, 3)
            np.testing.assert_allclose(q, (base+parts@m)[m], rtol=1e-10, atol=1e-9)
            assert q.max() <= 1e-8
            margins.append((rank(g, m), float(q.max())))
        print(s, j, level, margins, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
