"""Transfer the fixed two-bit tie to the unused arms of the 907 pair and control."""
from pathlib import Path
from random import Random
import sys

from noise774 import local
from paths886 import scale_channel


def run(bundle):
    with local(bundle) as (a, ns):
        for payload, a.seed in ((9060101,9010104), (9070101,9070101)):
            a.truth = Random(payload).randbytes(240)
            x = ns['render'](a.truth)
            channel = scale_channel(ns,855)
            for arm in ('aligned','advance','echo'):
                pcm = channel(x, arm)
                raw, soft, clean, variant = ns['observe'](pcm, 1920)
                row = ns['compare'](pcm, raw, soft, clean, variant)
                minimum = min(map(abs,soft))
                ties = [j for j in range(1920) if abs(soft[j]) == minimum]
                assert row['test'] == (ties[0] if clean and len(ties) == 1 else -1)
                after = bytearray(raw)
                if row['selected'] != row['whole']:
                    bit = row['test']
                    assert clean and bit >= 0
                    after[bit//8] ^= 1 << (bit%8)
                assert ns['digest'](after) == row['selected']
                errors = [i for i in range(1920) if (after[i//8]^a.truth[i//8]) & (1 << (i%8))]
                print(payload, arm, clean, row['errors'], minimum, ties, soft[930], soft[931], errors)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(Path(sys.argv[1]).resolve())
