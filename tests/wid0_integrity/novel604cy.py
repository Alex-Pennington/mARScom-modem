# SPDX-License-Identifier: GPL-3.0-or-later
"""Add at most 64 unique proposals outside two prior lists."""
from split604cx import read, listing, rescore, pack, RANKS, Path, np, sys, union


def novel(left, right, excluded, limit=64):
    seen = set(excluded)
    result = []
    streams = [iter(left), iter(right)]
    while streams and len(result) < limit:
        src = streams.pop(0)
        for w in src:
            if w not in seen:
                result.append(w)
                seen.add(w)
                streams.append(src)
                break
    return result


def original(z):
    # Drop the diagnostic suffix before deduplication. Keep all native visits.
    ids = z['ids'].tolist()
    assert len(ids) == 1537+8*820+821
    assert sorted(ids[:1537]) == sorted(z['pool'].tolist())
    return set(ids[:1537+8*820])


def report(source, cache, native, out):
    out.mkdir(exist_ok=True)
    for seed, j in RANKS:
        for a in (0, 1):
            for level in (-3, 8):
                c, u, bits, first, _ = read(source, seed, level, j, a)
                pooled = listing(rescore(c, union(u), first))[0].tolist()
                name = f'{seed}-{level}-{j}-{a}.npz'
                with np.load(cache/name) as z:
                    old, left = z['old'].tolist(), z['new'].tolist()
                    t = int(z['target'])
                    assert t == int(pack(bits))
                visited = set()
                if level == -3:
                    with np.load(native/f'cn-{seed}-{a}-{j}.npz') as z:
                        visited = original(z)
                        assert int(z['target']) == t and int(z['winner']) in visited
                else:
                    assert old[0] == left[0] == t
                prior = set(old) | visited
                added = novel(left, pooled, prior)
                assert not prior.intersection(added) and len(added) == min(
                    64, len((set(left) | set(pooled))-prior))
                errors = [(w^t).bit_count() for w in added]
                print(seed, j, a, level, len(set(old) & visited), len(added),
                      min(errors, default=None), sum(e <= 10 for e in errors),
                      (added.index(t)+1 if t in added else None), flush=True)
                np.savez(out/name, added=np.array(added, dtype=np.int64), target=t)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path, sys.argv[1:]))
