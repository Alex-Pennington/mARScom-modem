"""Reflect the observed residual around the intact waveform, without clipping."""
import json
from pathlib import Path
import sys

from cross885 import A, B
from gate884 import observe
from noise774 import local
from window887 import signals


def inspect(ns, a, pcm):
    run = ns['run']
    sync = []

    def logged(tool, *args, **kwargs):
        proc = run(tool, *args, **kwargs)
        if tool == 'appc_rx':
            b, = [json.loads(s) for s in proc.stdout.splitlines()
                  if s.startswith(b'{"type":"burst"')]
            sync.append(tuple(b[k] for k in ('start_sample', 'freq_offset_hz',
                                             'detect_metric', 'slips', 'variant')))
        return proc

    ns['run'] = logged
    try:
        obs, quality = observe(ns, pcm)
    finally:
        ns['run'] = run
    assert len(sync) == 2 and sync[0] == sync[1]
    row = ns['compare'](pcm, *obs)
    correct_sign = -1 if a.truth[1252//8] & (1 << (1252%8)) else 1
    return (sync[0], quality[0], correct_sign*obs[1][1252], row['clean'],
            row['errors'], row['test'], row['selected'] != row['whole'])


def reverse(x, y, start, stop):
    z = y[:]
    for i in range(start, stop):
        z[i] = 2*x[i]-y[i]
    assert sum((u-v)**2 for u, v in zip(x, y)) == sum((u-v)**2 for u, v in zip(x, z))
    return z


def run(bundle):
    with local(bundle) as (a, ns):
        for seed in (A, B):
            x, y, center = signals(a, ns, seed)
            target = slice(center-240, center+240)
            # Reference needed for signed soft and synchronization fields absent in 885.
            print('reference', inspect(ns, a, y))
            for shift in (-960, 0, 960):
                z = reverse(x, y, target.start+shift, target.stop+shift)
                if shift:
                    assert z[target] == y[target]
                print(shift, inspect(ns, a, z))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
