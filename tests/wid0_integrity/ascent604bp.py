# SPDX-License-Identifier: GPL-3.0-or-later
"""Bounded full-score ascent. Reference labels are used only after search."""
from full604bo import np, Path, sys, cached, features, direct, ball
from parity604bj import choose
from split604bj import agreed


def ascend(c, w, pool, limit=4):
    start = choose(pool, features(c, pool)@w)
    if start is None:
        return [], 'tie'
    path = [start]
    value = direct(c, start)@w
    for step in range(limit+1):
        rows = ball(path[-1])
        q = features(c, rows)@w
        if q.max() < value or np.isclose(q.max(), value, atol=1e-12, rtol=1e-12):
            return path, 'stop'
        if step == limit:
            return path, 'limit'
        winner = choose(rows, q)
        if winner is None:
            return path, 'tie'
        new = direct(c, winner)@w
        assert new > value and abs(new-q.max()) < 1e-8
        path.append(winner)
        value = new


def check(c, w, a, b, t):
    left, x = ascend(c, w, a)
    right, y = ascend(c, w, b)
    assert x != 'tie' and y != 'tie'
    def errors(path):
        return [int((v != t).sum()) for v in path]
    return (errors(left), x, errors(right), y, agreed(left[0], right[0]),
            agreed(left[-1], right[-1]))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, *args in cached(Path(sys.argv[1])):
        print(s, j, level, *check(*args), flush=True)
