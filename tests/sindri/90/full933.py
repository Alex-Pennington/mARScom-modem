"""Remove the oracle damage interval from the 932 comparison."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from wave932 import CASES, PINS, render


def cost(signal, template, size):
    assert len(signal) == len(template)
    total = 0.
    for start in range(0, len(signal), size):
        y = signal[start:start+size]
        x = template[start:start+size]
        power = x @ x
        gain = max(0., (x @ y) / power) if power else 0.
        r = y - gain*x
        total += r @ r
    return total


def run(root, directory):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core

    def values(pcm):
        return np.frombuffer(pcm, dtype='<i2').astype(float)

    groups = []
    for seed, patterns in CASES.items():
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        raw = [render(root, directory, a.truth, e) for e in patterns]
        for label, pcm in core.signals(raw[0], a):
            if label == 'pure':
                continue
            if label == 'noise':
                assert core.sha(pcm) == PINS[seed]
            groups.append((seed, label, values(pcm), list(map(values, raw))))

    for size in (792240, 28800):
        passed = True
        for seed, label, y, templates in groups:
            assert len(y) == 792240
            costs = [cost(y, x, size) for x in templates]
            passed &= costs[0] < min(costs[1:])
            print(size, seed, label, 'winner', np.argmin(costs),
                  [round(c-costs[0]) for c in costs])
        if passed:
            break


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
