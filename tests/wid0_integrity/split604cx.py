# SPDX-License-Identifier: GPL-3.0-or-later
"""Equal-slot interleaving of two different sources, without reference input."""
from regenerate604cw import read, listing, rescore, pack, RANKS, Path, np, sys
from union604ap import union


def split(left, right, limit=64):
    streams = [iter(left), iter(right)]
    chosen = {}
    for i in range(limit):
        source = i % 2
        for w in streams[source]:
            if w not in chosen:
                chosen[w] = source
                break
        else:
            raise ValueError('source exhausted')
    return list(chosen)


def inspect(old, revised, pooled, target):
    excluded = set(old)
    def rank(seq):
        return next((i for i, w in enumerate(seq, 1)
                     if w not in excluded and (w^target).bit_count() <= 10), None)
    merged = split(revised, pooled)
    return (rank(revised), rank(pooled), rank(merged),
            target in old[:64], target in merged, target == merged[0])


def report(d, cache):
    for seed, j in RANKS:
        for a in (0, 1):
            for level in (-3, 8):
                c, u, bits, first, _ = read(d, seed, level, j, a)
                p, _ = listing(rescore(c, union(u), first))
                with np.load(cache/f'{seed}-{level}-{j}-{a}.npz') as z:
                    assert pack(bits) == int(z['target'])
                    old, revised = z['old'].tolist(), z['new'].tolist()
                assert len(old) == len(revised) == len(p) == 1536
                print(seed, j, a, level, *inspect(old, revised, p.tolist(), int(pack(bits))),
                      flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
