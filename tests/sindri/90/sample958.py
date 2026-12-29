"""Use only the two observed PCM signals and their respective full-prefix lists."""
from itertools import combinations
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from hashlib import sha256

import numpy as np

from challenge956 import candidate, initial
from quarter957 import PINS, errors, packed, read, render, shifts
from slope939 import anchors, estimate, impair, cost


def evaluate(y, templates, delay):
    # Require every pair to select the same time windows under 939.
    pairs = [anchors(pair) for pair in combinations(templates, 2)]
    positions = [s for s, _ in pairs[0]]
    assert all([s for s, _ in pair] == positions for pair in pairs)
    assert positions == [24000, 744000]
    windows = [(s, np.mean([x[s:s+4800] for x in templates], axis=0)) for s in positions]
    lag, rate = estimate(y, windows)
    scores = [cost(y[32:-32], impair(x, lag, rate)[32:-32], len(y)) for x in templates]
    order = sorted(range(len(scores)), key=scores.__getitem__)
    err = max(abs(lag-delay+t*rate*1.e-6) for t in (0, len(y)-1))
    return order[0], round(scores[order[1]]-scores[order[0]]), round(err, 6)


def run(root, d, folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    for seed, pins in PINS.items():
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
        inputs = [(0, pcm, 0), *shifts(pcm, (.25, -.25))]
        assert tuple(core.sha(p)[:16] for _, p, _ in inputs) == pins
        paths = [read(folder, f'{seed}-{i}') for i in range(3)]
        assert all(packed(bits) == a.truth for bits, _ in paths)
        cache = {}
        for i, j in combinations(range(3), 2):
            left, right = paths[i][1], paths[j][1]
            mask, f, r = initial(left, right)
            if not mask:
                print(seed, i, j, 'bypass', len(errors(a.truth, packed(candidate(left)[0]))))
                continue
            words = list(dict.fromkeys(packed(candidate(v)[1]) for v in (left, right, f, r)))
            for word in words:
                if word not in cache:
                    cache[word] = np.frombuffer(render(root, d, word, ()), dtype='<i2').astype(float)
            for m in (i, j):
                lag, raw, clips = inputs[m]
                assert not clips
                k, margin, err = evaluate(np.frombuffer(raw, dtype='<i2').astype(float),
                                          [cache[w] for w in words], lag)
                print(seed, i, j, m, len(words), len(errors(a.truth, words[k])), margin, err, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
