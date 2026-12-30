# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold final stock and the direct-digit winner fixed across teacher changes."""
from damage604bw import Path, sys, np, digits, coherent, TARGETS, paths


def contrast(c, u, words, t):
    first, refined, _, _, stock = words
    teachers = np.stack((first, refined, stock, t))
    m = [coherent(c, u, labels) for labels in digits(teachers)]
    pool, d, _ = paths(m[0], width=24)
    q = m[0][np.arange(40), d].sum(1)
    assert (np.abs(q - q.max()) < 1e-10).sum() == 1
    v = pool[q.argmax()]
    di = digits(np.stack((stock, v, t)))
    margins = []
    for table in m:
        s = table[np.arange(40), di].sum(1)
        scale = np.ptp(table, axis=1).sum()
        margins.append((s[1]-s[0])/scale)
    return ([bool((pool == x).all(1).any()) for x in (stock, t)],
            [int((v != x).sum()) for x in (stock, t)], margins)


def report(folder):
    for seed, j in TARGETS.items():
        with np.load(folder/f'{seed}.npz', allow_pickle=False) as z:
            present, dist, diff = contrast(z['corr'], z['used'], z['words'], z['target'])
        print(seed, j, present, dist, np.round(100*np.array(diff), 6).tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
