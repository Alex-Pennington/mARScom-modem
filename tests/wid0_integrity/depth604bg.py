# SPDX-License-Identifier: GPL-3.0-or-later
"""Measure required depth within the correct start for both phase proposals."""
from proposals604bg import np, Path, sys, data, rescore, digits, paths
from integer604bg import count


def depth(c, u, teacher, t):
    center = np.zeros_like(u)
    center[:, u.shape[1]//2] = True
    soft = rescore(c, center, digits(teacher[None])[0])
    rank, last = count(t, soft)
    a, b = soft.reshape(40, 2).T/2
    words, _, _ = paths(np.column_stack((a+b, a-b, b-a, -a-b)), width=24)
    indices = np.flatnonzero((words == t).all(1))
    if last <= 24:
        assert rank <= indices.item() % 24+1 <= last
    elif rank > 24:
        assert not len(indices)
    return rank, last, int((words != t).sum(1).min())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed, j, c, u, words, t in data(Path(sys.argv[1])):
        print(seed, j, *[depth(c, u, w, t) for w in words[:2]], flush=True)
