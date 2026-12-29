"""Matched PCM comparison of second-place-inclusive prefix lists."""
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


def run(root, d, folders):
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
        scores = []
        for word in words:
            x = np.frombuffer(samples(word), dtype='<i2').astype(float)
            scores.append(cost(y, x, len(y)))
        order = sorted(range(len(scores)), key=scores.__getitem__)
        margin = scores[order[1]] - scores[order[0]]
        assert a.truth == sum(b << j for j, b in enumerate(bits)).to_bytes(240, 'little')
        print(label, kind, core.sha(inputs[kind])[:16], len(words), order[0]+1,
              round(margin), words[order[0]] == a.truth and margin > 0, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path, sys.argv[2:])))
