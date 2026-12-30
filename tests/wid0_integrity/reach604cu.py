# SPDX-License-Identifier: GPL-3.0-or-later
"""Check every eligible start on the shared 604cs failure."""
from bound604cq import audit, observer, build, np, Path, sys
from shadow604ct import panel, check
from dominance604cq import stronger


def report(d):
    row, = [r for r in panel() if r[:2] == (32126442, -4)]
    for a in (0, 1):
        with np.load(d/f'cn-{row[0]}-{a}-1.npz') as z:
            assert check(z) == (0, 0, True, False, False)
            t = int(z['target'])
            starts = [(i+1, (w^t).bit_count()) for i, w in enumerate(z['pool'].tolist())
                      if (w^t).bit_count() <= 10]
            assert len(starts) == 7 and len({int(z['pool'][i-1]) for i, _ in starts}) == 7
            words = np.unique(z['pool'])
            scores = dict(zip(z['ids'].tolist(), z['scores'], strict=True))
            triples = np.array([scores[w] for w in words])
            counts = [stronger(triples, np.searchsorted(words, z['pool'][i-1]))
                      for i, _ in starts]
            print(a, starts, 'dominators', counts, flush=True)
    exe = d/'reach604cu'
    build(exe, observer)
    audit(d, exe, row[0], [1], row=row)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
