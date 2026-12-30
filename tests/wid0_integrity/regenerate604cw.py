# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare two decision-directed lists at fixed width, mask and budget."""
from digit604bv import read, best, rescore, soft_metric, paths, RANKS, Path, sys, np


def pack(bits):
    return bits.astype(np.int64) @ (1 << np.arange(40))


def order(words, scores):
    assert len(np.unique(words)) == len(words) and np.isfinite(scores).all()
    return np.lexsort((-words, -scores))


def listing(soft):
    x, y = soft.reshape(40, 2).T / 2
    bits, labels, score = paths(np.column_stack((x+y, x-y, y-x, -x-y)), width=24)
    assert len(score) == 64*24
    np.testing.assert_allclose(score, soft_metric(bits, soft), rtol=0, atol=1e-10)
    words = pack(bits)
    idx = order(words, score)
    np.testing.assert_array_equal(bits[idx[0]], best(soft))
    return words[idx], labels[idx[0]]


def lists(c, mask, first):
    original, refined = listing(rescore(c, mask, first))
    revised, _ = listing(rescore(c, mask, refined))
    return original.tolist(), revised.tolist()


def grade(old, new, t, limit=64):
    seen = set(old)
    def stats(seq):
        dist = [(v^t).bit_count() for v in seq[:limit]]
        return min(dist), sum(d <= 10 for d in dist), dist[0]
    fresh = [w for w in new[:limit] if w not in seen]
    return stats(old), stats(new), len(fresh), sum((v^t).bit_count() <= 10 for v in fresh)


def report(source, cache):
    cache.mkdir(exist_ok=True)
    for seed, j in RANKS:
        for a in (0, 1):
            for level in (-3, 8):
                c, u, bits, first, _ = read(source, seed, level, j, a)
                old, new = lists(c, u, first)
                target = int(pack(bits))
                if level == -3:
                    low = target
                else:
                    assert low == target
                print(seed, j, a, level, *grade(old, new, target), flush=True)
                np.savez(cache/f'{seed}-{level}-{j}-{a}.npz', old=old, new=new, target=target)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
