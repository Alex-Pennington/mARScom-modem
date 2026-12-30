# SPDX-License-Identifier: GPL-3.0-or-later
"""Rotate only the scoring masks, leaving the 40-symbol signal unwrapped."""
from split604bj import np, Path, sys, features, masked, agreed, select
from parity604bj import choose
from list514 import digits
from labels604ao import RANKS
from source604ax import TARGETS


def cached(folder):
    keys = [(s, j, 'source') for s, j in TARGETS.items()]
    keys += [(s, j, level) for s, j in RANKS for level in (-3, 8)]
    for s, j, level in keys:
        with np.load(folder/f'{s}_{j}_{level}.npz', allow_pickle=False) as x:
            c, w, a, b, t = [x[k] for k in ('c', 'w', 'a', 'b', 't')]
        assert c.shape == (40, 15, 4) and a.shape == b.shape == (1536, 40)
        assert w.shape == (30,) and np.isclose(w.sum(), 1)
        yield s, j, level, c, w, a, b, t


def scores(c, w, words, masks):
    idx = (w[:15]+w[15:]) > 0
    z = c[:, idx][np.arange(40), :, digits(words)]
    energy = np.abs(z)**2@w[:15][idx]
    total = masks.astype(float)@energy.T
    for lag in range(1, 9):
        phase = (z[:, lag:]*z[:, :-lag].conj()).real@w[15:][idx]
        same = masks[:, lag:] & masks[:, :-lag]
        total += ((9-lag)/36)*(same.astype(float)@phase.T)
    return total


def windows():
    keep = (np.arange(40)[None, :]-np.arange(40)[:, None]) % 40 < 20
    assert np.array_equal(keep[:20], ~keep[20:])
    return keep


def inspect(c, w, a, b, t, keep):
    left, right = scores(c, w, a, keep), scores(c, w, b, ~keep)
    for i in (0, 19, 20, 39):
        for m, pool, q in ((keep[i], a, left[i]), (~keep[i], b, right[i])):
            np.testing.assert_allclose(q, features(masked(c, m), pool)@w,
                                       rtol=1e-10, atol=1e-10)
    exact, wrong, ties = [], [], []
    for i, (x, y) in enumerate(zip(left, right, strict=True)):
        p, q = choose(a, x), choose(b, y)
        if p is None or q is None:
            ties.append(i)
        elif agreed(p, q):
            for m, pool in ((keep[i], a), (~keep[i], b)):
                assert agreed(p, select(masked(c, m), w, pool))
            errors = int((p != t).sum())
            if errors:
                wrong.append((i, errors))
            else:
                exact.append(i)
    return len(exact), wrong, ties


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for s, j, level, *args in cached(Path(sys.argv[1])):
        print(s, j, level, *inspect(*args, windows()), flush=True)
