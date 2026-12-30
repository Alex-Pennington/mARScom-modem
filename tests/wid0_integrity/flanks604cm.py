# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the first 24 native proposals supply useful context for 18-bit segments?"""
from edges604cl import np, Path, sys, span, contributions, place


def signs():
    # Output i uses current bit i+6 and the preceding six.
    words = np.arange(4096)
    units = np.eye(2)
    return np.stack([contributions(words, np.tile(u, (40, 1)))[:, 6:12]
                     for u in units], axis=-1)


def components(w, t, soft, s, table):
    labels, first = np.unique(span(w, s, 18), return_index=True)
    i = np.flatnonzero(labels == span(t, s, 18))
    if not len(i):
        return None
    inside = contributions(w[first], soft)[:, (s+np.arange(6, 18))%40].sum(1)
    def score(pos):
        return (table*soft[(pos+np.arange(6))%40]).sum((1, 2))
    left = score(s)[np.arange(64)[:, None] + ((labels & 63)<<6)]
    right = score(s+18)[(labels >> 12) + (np.arange(64)[:, None]<<6)]
    a, b = (span(w[:24], (s+offset)%40, 6) for offset in (-6, 18))
    u, v = (span(t, (s+offset)%40, 6) for offset in (-6, 18))
    full = contributions(place(labels, s, w[0]), soft)[:, (s+np.arange(24))%40].sum(1)
    np.testing.assert_allclose(inside+left[a[0]]+right[b[0]], full, atol=1e-10, rtol=1e-12)
    return int(i[0]), inside, left, right, a, b, u, v


def evaluate(data):
    i, inside, left, right, a, b, u, v = data

    def rank(q):
        return (q >= q[..., i, None]-1e-10).sum(-1)

    l, r = left[a], right[b]
    all_ranks = rank(inside+l[:, None, :]+r[None, :, :])
    mean = rank(inside+l.mean(0)+r.mean(0))
    diag = all_ranks.diagonal()
    return [mean, (a==u).sum(), (b==v).sum(), ((a==u)&(b==v)).sum(),
            diag.min(), (diag<=24).sum(), all_ranks.min(), all_ranks.max(),
            (all_ranks<=24).sum(), (rank(inside+left[u]+r)<=24).sum(),
            (rank(inside+l+right[v])<=24).sum(), (all_ranks==1).sum()]


def report(d):
    table = signs()
    for seed, j in [(29126417, 0), (30126424, 3), (30126424, 4), (30126424, 8)]:
        for arm in (0, 1):
            with np.load(d/f'cl-{seed}-{arm}-{j}.npz') as data:
                w, t, soft = data['ranked'], int(data['target']), data['soft']
            rows = {s: evaluate(z) for s in range(40) if (z := components(w, t, soft, s, table))}
            a = np.array(list(rows.values()))
            if seed == 29126417:
                print("outside top 24", {s: list(map(int, z)) for s, z in rows.items() if z[6] > 24})
            print(seed, j, arm, 'present', len(a), 'example', list(map(int, rows[16])),
                  'mean/same/pair top24', (a[:, [0,4,6]] <= 24).sum(0).tolist(),
                  'correct left/right/both same', (a[:, 1:4] > 0).sum(0).tolist(),
                  'oracle left/right', (a[:, 9:11] > 0).sum(0).tolist(),
                  'any first', (a[:, 11] > 0).sum(), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
