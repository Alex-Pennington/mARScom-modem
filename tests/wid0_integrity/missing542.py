# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc candidate admission and scoring checks. Reference injection
is a labelled diagnostic only, never a decoder proposal or parser input.
"""
from pathlib import Path
from unittest.mock import patch
import attribution541
import project532
from list514 import paths
from consensus540 import score, receiver, reference, np
from challenge539 import shifted, losses
from delivered538 import audit


def diagnose(s, i):
    z, base, band, delay, freq = receiver(s, i)
    truth = reference(s, i)
    original = score(z, base, band, delay, freq)
    adjusted = [shifted(z, band, freq, delay, j-1) for j in range(3)]
    with patch.object(project532, 'paths', lambda q, n: paths(q, 24)):
        extended = [project532.project(model, k%3)[0]
                    for k, model in enumerate(adjusted + [z]*3)]
    for small, large in zip(original['pools'], extended):
        assert np.isin(small, large).all()
    print(s, i, 'coverage at 24', [int(truth in p) for p in extended],
          'nearest', [min(int(w ^ truth).bit_count() for w in p) for p in extended])
    for width, pool in [(2, original['words']), (24, np.unique(np.concatenate(extended+[np.array(base)])))]:
        union = np.union1d(pool, [truth])
        idx = np.searchsorted(union, truth)
        print('width', width, 'listed', truth in pool, 'size before injection', len(pool), flush=True)
        for name, model in [('native', z), ('aligned', adjusted[1])]:
            for radius in (3, 5):
                v = losses(model, union, radius)
                gap = v-v[idx]
                rank = 1 + int((gap.sum(1) < -1e-7).sum())
                stable = gap.sum(1)-np.maximum(0, gap.max(1))
                stable[idx] = np.inf
                k = v.sum(1).argmin()
                print(name, radius, 'reference rank', rank, 'winner errors',
                      int(union[k]^truth).bit_count(), 'deletion lead',
                      round(float(stable.min()), 4), flush=True)


if __name__ == '__main__':
    with patch.object(attribution541, 'OUT', Path('paired542')):
        attribution541.audit(5420505)
    audit(5420505, (1,))
    diagnose(5420505, 1)
