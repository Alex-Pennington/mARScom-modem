# SPDX-License-Identifier: GPL-3.0-or-later
"""Cross phase extrapolation and propagated gain uncertainty. Hold out
the original hard intervals. Rejection on any reversal suffices.
"""
from time import process_time
import numpy as np
from forecast550 import cases, shortlist, forecast, anchors
from predictive550 import TIMINGS, PROBES, models, history_scale
from joint550 import evaluate


def run():
    for n, p, h, grid in cases():
        if n not in PROBES:
            continue
        start = process_time()
        group, support, full = shortlist(p, h, grid)
        assert support and full.min() > 1e-7
        bank, f, rot, prior = forecast(p, h)
        recent, lag = anchors(p, h[0][0][0].lag)[1]
        scale = history_scale(p, recent, lag, f, prior)
        rival, j, side, drops = PROBES[n]
        z = bank[TIMINGS.index(j)]
        waves = models(z, [group[0], group[rival]])[1]
        for drop in ([40, *drops] if n == 5471002 else drops):
            a, b = [evaluate(z, grid[j]*rot, f, prior, scale, side, w, drop, True)[0]
                    for w in waves]
            gap = b-a
            gap[0] /= scale
            print(n, drop, 'fixed, propagated, conditional',
                  gap[[0,2,4]].round(5), flush=True)
        print('CPU', round(process_time()-start, 3), flush=True)


if __name__ == '__main__':
    run()
