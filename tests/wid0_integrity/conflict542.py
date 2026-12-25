# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc. Can both original and frequency-corrected lists be retained?
Compare held-out interval leaders on all three changed draws and B1.
No native pass is reused across innovations. No payload edits.
"""
from copy import copy
from unittest.mock import patch
from anchor542 import choose, receiver, shifted, draws, np, times, reference
from challenge539 import project532, paths, losses


def inspect(s, i, first, indices):
    z, base, band, delay, f = receiver(s, i)
    hz = choose(s, i, band, delay, f)
    grids = draws(s, i, z, first, f)
    models = [shifted(z, band, f, delay, j-1) for j in range(3)]
    aligned = models[1]
    rotation = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    for k in indices:
        native = copy(z)
        native.y = grids[k]
        for m in models:
            m.y = grids[k]
        corrected = copy(aligned)
        corrected.y = grids[k]*rotation
        with patch.object(project532, 'paths', lambda q,n: paths(q,2)):
            rows = [project532.project(m, j%3) for j,m in enumerate(
                    models+[native]*3)]
            rows.append(project532.project(corrected, 1))
        pools = [row[0] for row in rows]
        if k == 0:
            pools.append(np.asarray(base))
        words = np.unique(np.concatenate(pools))
        truth = reference(s, i)
        err = lambda w: int(w^truth).bit_count()
        print(s, 'noise', first+k-1 if k else 'original', 'old/new center',
              [err(rows[j][2]) for j in (1, 6)], 'membership',
              [int(truth in p) for p in pools], flush=True)
        for name, m in [('native', native), ('aligned', aligned), ('rotated', corrected)]:
            checks = []
            for radius in (3, 5):
                v = losses(m, words, radius)
                j = v.sum(1).argmin()
                delta = np.delete(v,j,axis=0)-v[j]
                stable = (delta.sum(1)-np.maximum(0,delta.max(1))).min()
                checks.append((err(words[j]),round(float(stable),4)))
            print(name, checks, flush=True)


if __name__ == '__main__':
    inspect(5420505, 1, 5425001, (0, 7, 8))
    inspect(5411503, 5, 5425041, (1,))
