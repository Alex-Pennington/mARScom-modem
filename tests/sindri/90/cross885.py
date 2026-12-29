"""Cross two payloads with paired disturbance draws without changing the receiver."""
import array
from pathlib import Path
from random import Random
import sys

from gate884 import observe
from noise774 import local

A, B = 7700114, 8850101


def aligned(ns, x, seed, sigma):
    clamp = ns['clamp']
    broad, fine = Random(seed+9000000), Random(seed+37000000)
    return array.array('h', (clamp(clamp(v+broad.gauss(0, sigma))+4*fine.gauss(0, 1))
                             for v in x))


def measure(ns, pcm):
    obs, quality = observe(ns, pcm)
    row = ns['compare'](pcm, *obs)
    _, soft, clean, _ = obs
    ranked = sorted(range(1920), key=lambda j: (abs(soft[j]), j))
    after = set(row['errors'])
    if row['selected'] != row['whole']:
        assert row['test'] >= 0 and clean
        after.symmetric_difference_update([row['test']])
    print(quality[0], clean, row['errors'], ranked.index(1252)+1,
          row['test'], sorted(after), flush=True)
    return row, after


def run(bundle):
    with local(bundle) as (a, ns):
        for payload in (A, B):
            a.truth = Random(payload).randbytes(240)
            source = ns['render'](a.truth)
            print(payload, 'intact', end=' ')
            row, after = measure(ns, source)
            assert row['clean'] and not row['errors'] and not after
            for a.seed in (A, B):
                assert aligned(ns, source, a.seed, 900) == ns['channel'](source, 'aligned')
                for sigma in (900, 855, 810):
                    if payload == a.seed == A and sigma == 900:
                        continue  # 884 aligned
                    print(payload, a.seed, sigma, end=' ')
                    measure(ns, aligned(ns, source, a.seed, sigma))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
