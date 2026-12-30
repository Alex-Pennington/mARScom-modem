# SPDX-License-Identifier: GPL-3.0-or-later
"""Two expansions from a fixed shortlist on 29126417 block zero."""
from bound604cq import replay, Path, sys, np, cases, expand, chdir, TemporaryDirectory
from parent604cn import pack


def rank(words, q):
    return sorted(set(words), key=lambda w: (q[w], w), reverse=True)


def improve(parents, q):
    by_parent = {w: rank((v for v in expand([w]) if q[v] > q[w]), q) for w in parents}
    return rank((v for group in by_parent.values() for v in group), q), by_parent


def query(d, base, row, pending, scores):
    with TemporaryDirectory() as tmp, chdir(tmp):
        for a, words in enumerate(pending):
            Path(f'query-{a}-0').write_text(''.join(f'{w}\n' for w in words))
        obs, log = replay(d, d/'score604cz', row)
    assert obs == base
    for a, words in enumerate(pending):
        rows = [s.split() for s in log if s.startswith(f'BoundCQ query-{a}-0 ')]
        assert [int(x[2]) for x in rows] == words
        for _, _, w, s in rows:
            v = float.fromhex(s)
            assert np.isfinite(v) and scores[a].setdefault(int(w), v) == v


def load(extra, a):
    with np.load(extra/f'cz-29126417-0-{a}.npz') as z:
        q = dict(zip(z['ids'].tolist(), z['scores'].tolist(), strict=True))
        starts = z['ordered'].tolist()
        assert rank(starts, q) == starts and len(starts) == 64
        return q, starts, int(z['winner']), int(z['target'])


def report(d, extra):
    row = dict(cases())['low-29126417']
    base, _ = replay(d, d/'baseline', row)
    scores, starts, winners, targets = zip(*(load(extra, a) for a in range(2)))
    parents = [words[:32] for words in starts]
    best = list(winners)
    for stage in (1, 2):
        pending = [sorted(set(expand(group)) | set(group)) for group in parents]
        query(d, base, row, pending, scores)
        for a, q in enumerate(scores):
            t = targets[a]
            assert t == pack(base[1], 0) and winners[a] == pack(base[2][a][-1], 0)
            ordered, groups = improve(parents[a], q)
            best[a] = rank([best[a], *starts[a], *ordered], q)[0]
            # Diagnostics only. Reference does not enter the search.
            near = [(i+1, w) for i, w in enumerate(ordered) if (w^t).bit_count() <= 2]
            local = [(i+1, k+1) for i, group in enumerate(groups.values())
                     for k, v in enumerate(group) if (v^t).bit_count() <= 2]
            parents[a] = ordered[:8]
            print(stage, a, 'queries', len(pending[a]), 'improve', len(ordered),
                  'near', [i for i, w in near], 'local', local,
                  'kept', [(w^t).bit_count() for w in parents[a]],
                  'best', (best[a]^t).bit_count(), best[a] == winners[a], flush=True)
            np.savez(extra/f'db-{a}-{stage}.npz', ids=list(q), scores=list(q.values()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*(Path(x).resolve() for x in sys.argv[1:]))
