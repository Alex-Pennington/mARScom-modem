# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare distinct local substrings against best occurrence in native order."""
from local604cl import Path, np, sys, contributions


def span(words, start, width):
    return ((words >> start) | (words << (40-start))) & ((1 << width)-1)


def ranks(words, target, costs, start, width=18):
    assert 6 < width <= 40 and 0 <= start < 40
    labels, first, inverse = np.unique(span(words, start, width), return_index=True, return_inverse=True)
    weights = costs[:, np.arange(start+6, start+width)%40].sum(1)
    score = weights[first]
    np.testing.assert_array_equal(score[inverse.ravel()], weights)
    want = span(target, start, width)
    if want not in labels:
        return 0, 0, 0, len(labels)
    i, = np.flatnonzero(labels == want)
    # Present all ties against the transmitted substring, including itself.
    same = int((score == score[i]).sum())
    return int((first <= first[i]).sum()), int((score >= score[i]).sum()), same, len(labels)


def report(d):
    for seed, block in [(29126417, 0), (30126424, 3), (30126424, 4), (30126424, 8)]:
        for a in (0, 1):
            with np.load(d/f'cl-{seed}-{a}-{block}.npz') as data:
                w, t = data['ranked'], int(data['target'])
                c = contributions(w, data['soft'])
            rows = [ranks(w, t, c, j) for j in range(40)]
            g, l, ties, n = np.array(rows).T
            if seed == 29126417:
                assert span(int(w[114]), 16, 18) == span(t, 16, 18)
                assert not (span(w[:114], 16, 18) == span(t, 16, 18)).any()
            print(seed, block, a, 'example', rows[16], 'absent', sum(g == 0), 'global/local <=24',
                  sum((g > 0) & (g <= 24)), sum((l > 0) & (l <= 24)), 'tied', sum(ties > 1),
                  'better/equal/worse', sum(l < g), sum((l == g) & (g > 0)), sum(l > g),
                  'local max', max(l), 'distinct', min(n), max(n))
            if not a:
                print('rank pairs', [(i, x[0], x[1]) for i, x in enumerate(rows) if x[0] and
                                       (seed == 29126417 or x[1] > 24)])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]).resolve())
