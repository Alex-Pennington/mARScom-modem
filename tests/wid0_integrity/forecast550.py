# SPDX-License-Identifier: GPL-3.0-or-later
"""One-step phase extrapolation from two agreed words. Keep most recent
lag and use the actual previous phase for the history fit. No suffix.
"""
from time import process_time
from unittest.mock import patch
import numpy as np
from alignment549 import anchors, shifted, BAND, read, previous
from challenge549 import cases, shortlist, challenge, reference


def forecast(p, h):
    a = anchors(p, h[0][0][0].lag)
    recent, lag = a[1]
    phase = 2*recent-a[0, 0]
    f, rot = h[2:4]
    carrier = read(p.seed).frequency
    bank = [shifted(p.z, BAND, carrier, lag, phase+j-1) for j in (1, 0, 2)]
    def earlier(z, b, c, d, s):
        return shifted(z, b, c, d, s+recent)
    with patch('kernel547.shifted', earlier):
        prior = previous(p, bank[0], f)
    print('forecast', p.seed, 'phase lag', round(phase, 5), round(lag, 5), flush=True)
    return bank, f, rot, prior


def run():
    cache = {}
    for n, p, h, y in cases():
        start = process_time()
        group, support, full = shortlist(p, h, y)
        if not support or full.min() <= 1e-7:
            print(n, 'abstain', support, full.round(3), flush=True)
            continue
        if p.seed not in cache:
            cache[p.seed] = forecast(p, h)
        bank, f, rot, prior = cache[p.seed]
        results = np.array([challenge(z, y[j]*rot, f, rot, prior, side, group)
                            for z, j in zip(bank, (1, 0, 2)) for side in (0, 1)])
        truth = reference(p.seed, p.block)
        print(n, 'errors', [(w^truth).bit_count() for w in group],
              'nominal/deletion/refit minima', results[:, :, :3].min(0).round(4).tolist(),
              'failures', np.column_stack([(results[:, :, 0]<=1e-7).sum(0),
                                           results[:, :, 3:].sum(0)]).astype(int).tolist(),
              'CPU', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
