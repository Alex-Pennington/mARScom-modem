# SPDX-License-Identifier: GPL-3.0-or-later
"""Grade truth among the actual visits, excluding duplicate queries."""
from archive604de import CALLS, Path, sys, np, rank, expand, improve


def report(d):
    for seed in CALLS:
        for a in (0, 1):
            with np.load(d/f'de-{seed}-{a}.npz') as z:
                q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
                t, win, after = map(int, (z['target'], z['winner'], z['after']))
                starts = z['start'].tolist()
            ordered = rank(q, q)
            assert ordered[0] == after and win == after and t in q
            assert rank(starts, q) == starts
            parents = starts[:32]
            for _ in range(2):
                assert set(expand(parents)) <= q.keys()
                parents = improve(parents, q)[0][:8]
            print(seed, a, len(ordered), ordered.index(t)+1, round(q[win]-q[t], 9))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
