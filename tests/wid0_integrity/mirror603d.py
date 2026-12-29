# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen 603d attribution on disjoint simulated controls, never a receive rule."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from train603c import ablate, capture, closed, encode, instrument, rake, ramp

SEEDS = (29120103, 29120104)


def collect(build, out):
    out.mkdir()
    for seed in SEEDS:
        with TemporaryDirectory(dir=out) as temp:
            work = Path(temp)
            bits, base, noise, start = ramp.fixture(build, work, seed)
            for sign in (0, -1, 1):
                y = base if sign == 0 else ramp.fourier(base, ramp.delay(len(base), start, sign))[0]
                row = capture(build, work, y+noise, allow_call=True)
                np.savez_compressed(out/f'{seed}-{sign}.npz', bits=bits, **row)


def audit(out):
    print('seed sign recovery first/refined/final whole-final native/-1/+1/-2/+2')
    for seed in SEEDS:
        for sign in (0, -1, 1):
            with np.load(out/f'{seed}-{sign}.npz') as z:
                target = z['bits'][40:80]
                words, train = z['words'], z['train']
                np.testing.assert_array_equal(encode(words[0]), train)
                replay = rake(z['corr'], z['used'], train)
                assert np.max(abs(replay-z['soft'][1])) < 1e-10
                for soft in (z['soft'][1], replay):
                    np.testing.assert_array_equal(closed(soft), words[1])
                full = 'fields' not in z or z['fields'][2]
                if seed == 29120103 and sign:
                    if sign == 1:
                        print('wrong positions', np.flatnonzero(z['delivered'] != z['bits']))
                        print('scores', z['scores'])
                    for j, w in enumerate(z['all_words'][:6]):
                        truth = z['bits'][40*j:40*(j+1)]
                        print('stage', j, round(float(z['quality'][j]), 6), z['alt'][j],
                              j in z['calls'], (w != truth).sum(axis=1).tolist())
                        if full:
                            np.testing.assert_array_equal(z['delivered'][40*j:40*(j+1)], w[2])
                print(seed, sign, bool(z['called']), (words != target).sum(axis=1).tolist(),
                      (z['delivered'] != z['bits']).sum() if full else 'no EOM', ablate(z), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    parser.add_argument('--cached', action='store_true')
    args = parser.parse_args()
    out = args.out.resolve()
    if not args.cached:
        with TemporaryDirectory() as tmp:
            build = Path(tmp)
            ramp.build(Path(__file__).resolve().parents[2], build)
            instrument(build)
            collect(build, out)
    audit(out)
