# SPDX-License-Identifier: GPL-3.0-or-later
"""Challenge the fitted 604eo ratio against neighboring wrong proposals."""
from paired604eo import cases, np, Path, sys, interval, gaps, witness, EPS


def pools(d):
    seen = set()
    for key, c, words, w, t in cases(d):
        seed, j, pos = key
        if pos != 1:
            continue
        assert w == words[0] and (seed, j) not in seen
        seen.add((seed, j))
        yield seed, j, c, words, t
    assert len(seen) == 8


def all_rows(d):
    for seed, j, c, words, t in pools(d):
        for i, w in enumerate(words[:8], 1):
            g = gaps(c, words, int(w))
            bounds = interval(g)
            margin = float(((g[:, 0]+2*g[:, 1])/3).min())
            assert (margin > EPS) == (bounds[0] < 1/3 < bounds[1])
            fitted = i <= (2 if seed == 4803416 else 1)
            if fitted:
                assert (w == t) == (margin > EPS)
            else:
                assert w != t
            yield (seed, j, i), int((int(w)^t).bit_count()), fitted, margin, bounds


def constraints(rows):
    exact = [(key, b) for key, e, _, _, b in rows if not e]
    left = max(exact, key=lambda x: x[1][0])
    right = min(exact, key=lambda x: x[1][1])
    lo, hi = left[1][0], right[1][1]
    conflicts = [key for key, e, _, _, (a, b) in rows if e and a <= lo and b >= hi]
    return left, right, conflicts


def report(d):
    rows = list(all_rows(d))
    assert len(rows) == 64 and sum(r[2] for r in rows) == 10
    for key, errors, fitted, margin, ab in rows:
        if not fitted and margin > EPS:
            print(key, errors, margin, ab)
    for fitted, truth in [(True, True), (True, False), (False, False)]:
        group = [m for _, e, fit, m, _ in rows if fit == fitted and (e == 0) == truth]
        print('fitted', fitted, 'exact', truth, sum(m > EPS for m in group), len(group))
    print('witness', witness([(e == 0, b) for _, e, _, _, b in rows]))
    print('bounds and unavoidable rivals', constraints(rows))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
