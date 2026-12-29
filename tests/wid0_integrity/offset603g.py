# SPDX-License-Identifier: GPL-3.0-or-later
"""Check whether native training predicts the stronger adjacent RAKE offset."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from train603c import ablate, capture, closed, encode, instrument, rake, ramp


def contrast(corr, train):
    x = corr[np.arange(40), :, train][:, [6, 8]]
    distance = abs(np.arange(40)[:, None]-np.arange(40))
    w = np.maximum(9-distance, 0).astype(float)
    np.fill_diagonal(w, 0)
    g = (w/w.sum(axis=1, keepdims=True)) @ x
    # Improvement over zero prediction of the trained complex coefficient.
    left, right = (abs(x)**2-abs(x-g)**2).sum(axis=0)
    return (left-right)/(abs(x)**2).sum()


def extra(build, dest):
    dest.mkdir()
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        bits, base, noise, start = ramp.fixture(build, work, 29120107)
        for name, y in [('base', base), ('plus', ramp.fourier(base, ramp.delay(len(base), start, 1))[0]),
                        ('minus', ramp.fourier(base, ramp.delay(len(base), start, -1))[0])]:
            data = capture(build, work, y+noise, allow_call=True)
            assert data['fields'][2] == 1
            assert (data['delivered'] != bits).sum() == (28 if name == 'minus' else 0)
            np.savez_compressed(dest/f'{name}.npz', **data, bits=bits)


def run(old, fresh, new):
    inputs = [old/f'{seed}-{arm}.npz' for seed in ramp.HELD for arm in ('base', 'fourier')]
    inputs += [fresh/f'{seed}-{s}.npz' for seed in (29120103, 29120104) for s in (0, 1, -1)]
    inputs += [new/f'{name}.npz' for name in ('base', 'plus', 'minus')]
    for path in inputs:
        with np.load(path) as z:
            score = contrast(z['corr'], z['train'])
            assert np.isfinite(score)
            target = z['bits'][40:80]
            np.testing.assert_array_equal(encode(z['words'][0]), z['train'])
            soft = rake(z['corr'], z['used'], z['train'])
            assert np.max(abs(soft-z['soft'][1])) < 1e-10
            np.testing.assert_array_equal(closed(soft), z['words'][1])
            truth = contrast(z['corr'], encode(target))
            print(path.stem, round(score, 5), round(truth, 5), ablate(z)[:3])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    old, fresh, new = map(Path, sys.argv[1:4])
    if sys.argv[4:] == ['capture']:
        with TemporaryDirectory() as tmp:
            build = Path(tmp)
            ramp.build(Path(__file__).resolve().parents[2], build)
            instrument(build)
            extra(build, new)
    run(old, fresh, new)
