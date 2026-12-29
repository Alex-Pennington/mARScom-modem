"""Timing sensitivity of the frozen 936 comparison, with no alignment search."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from full933 import cost
from list935 import captures, prefixes
from wave932 import PINS, render


def pairs(root, d, folders):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    last = None
    for label, kind, (bits, v) in captures(*folders):
        # Build the list solely from the retained soft values.
        paths = prefixes(v, k=2)
        words = [word.to_bytes(240, 'little') for _, word in paths]
        assert len(set(words)) == len(words) >= 2
        seed = int(label.split('-')[0])
        if seed != last:
            last = seed
            templates = {}

            def samples(word):
                if word not in templates:
                    templates[word] = render(root, d, word, ())
                return templates[word]

            a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
            inputs = dict(core.signals(samples(a.truth), a))
            if seed in PINS:
                assert core.sha(inputs['noise']) == PINS[seed]
        y = np.frombuffer(inputs[kind], dtype='<i2').astype(float)
        assert len(y) == 792240
        assert len(words) == 2
        xs = [np.frombuffer(samples(w), dtype='<i2').astype(float) for w in words]
        assert a.truth == sum(b << j for j, b in enumerate(bits)).to_bytes(240, 'little')
        yield label, kind, y, xs, words.index(a.truth)


def compare(y, xs, offset, crop=8):
    stop = len(y)-crop
    signal = y[crop:stop]
    scores = []
    for x in xs:
        template = x[crop-offset:stop-offset]
        assert len(template) == len(signal)
        scores.append(cost(signal, template, len(signal)))
        # The nonnegative fit cannot explain energy with negative correlation.
        dot = signal @ template
        check = signal @ signal - max(0., dot)**2 / (template @ template)
        assert abs(check - scores[-1]) < 1
    return scores[1] - scores[0]


def run(root, d, folders):
    offsets = (-8, -4, -1, 0, 1, 4, 8)
    print('rival minus correct', offsets)
    for label, kind, y, xs, ref in pairs(root, d, folders):
        margins = [compare(y, xs, lag)*(1-2*ref) for lag in offsets]
        assert margins[3] > 0
        print(label, kind, [round(m) for m in margins], flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path, sys.argv[2:])))
