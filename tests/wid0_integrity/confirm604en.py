# SPDX-License-Identifier: GPL-3.0-or-later
"""Test unanimous tap confirmation on fixed competitors and controls."""
from fixed604em import Path, sys, np, components, encoded, eligible
from lagtransfer604ek import roster, digits
from laglist604el import rank


def margins(taps, words, teacher):
    labels = digits((words[:, None] >> np.arange(40)) & 1)
    i, = np.flatnonzero(words == teacher)
    np.testing.assert_array_equal(labels[i], encoded(int(teacher)))
    q = components(taps, labels[i])
    scores = q[:, np.arange(40), labels].sum(2)
    assert np.isfinite(scores).all()
    gaps = scores[:, i] - scores[:, words != teacher].max(1)
    return gaps


def confirms(gaps):
    assert gaps.shape == (2,) and np.isfinite(gaps).all()
    return bool((gaps > 1e-9).all())


def cases(d):
    for j in (2, 6):
        with np.load(d/f'dy-4803416-{j}.npz') as z:
            taps = z['corr'][:, z['used'].any(0), :]
        with np.load(d/f'el-4803416-{j}.npz') as z:
            words, t = z['words'], int(z['target'])
        for i, w in enumerate(words[:2], 1):
            yield (4803416, j, i), taps, words, int(w), t
    for _, seed, j, path in roster(d):
        with np.load(path) as z:
            u = z['used']
            if not eligible(u):
                continue
            taps = z['corr'][:, u.any(0), :]
        with np.load(d/f'eb-{seed}-{j}.npz') as z:
            words, t = z['words'], int(z['target'])
        ordered, _ = rank(taps, words)
        assert ordered[0] == t
        yield (seed, j, 1), taps, ordered, int(ordered[0]), t


def report(d):
    tally = []
    for key, taps, words, w, t in cases(d):
        g = margins(taps, words, w)
        tally.append((w == t, confirms(g)))
        print(*key, (w^t).bit_count(), g)
    assert len(tally) == 10 and sum(t for t, _ in tally) == 7
    for truth in (True, False):
        group = [yes for correct, yes in tally if correct == truth]
        print('exact', truth, 'confirmed', sum(group), 'of', len(group))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
