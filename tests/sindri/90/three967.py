"""Find the three cheapest full prefixes, then score their waveform residuals."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from count941 import best, metric
from prefix918 import EDGES
from quarter957 import PINS, errors, packed, render, shifts
from rank966 import inputs
from sample958 import evaluate


def three(v):
    # Keep three paths per state. All their possible continuations are common.
    assert len(v) == 3840
    live = [[(0, 0)]] + [[] for _ in range(63)]
    for j, (u, w) in enumerate(zip(v[::2], v[1::2], strict=True)):
        nxt = [[] for _ in range(64)]
        for s, bit, t, x, y in EDGES:
            extra, mask = 2*(u*x+w*y), bit << j
            for cost, path in live[s]:
                nxt[t].append((cost+extra, path | mask))
        live = [sorted(paths)[:3] for paths in nxt]
    top = sorted(pair for paths in live for pair in paths)[:3]
    costs = best(v)
    assert [c for c, _ in top] == costs[:3]
    words = []
    for c, path in top:
        bits = [(path >> j) & 1 for j in range(1920)]
        assert metric(bits, v) == c
        words.append(packed(bits))
    assert len(set(words)) == 3
    return words, costs[2] == costs[3]


def select(root, d, raw, delay, v):
    words, tied = three(v)
    if tied:
        return words, 'boundary-tie', 0, None
    templates = [np.frombuffer(render(root, d, w, ()), dtype='<i2').astype(float)
                 for w in words]
    try:
        k, margin, err = evaluate(np.frombuffer(raw, dtype='<i2').astype(float),
                                  templates, delay)
    except AssertionError as exc:
        # A frozen 958 window precondition can fail on unrelated templates.
        if exc.__traceback__.tb_next.tb_frame.f_code != evaluate.__code__:
            raise
        return words, 'window-failure', 0, None
    return words, k+1 if margin > 0 else 'unresolved', margin, err


def run(root, d, folder):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    for seed, i, truth, v in inputs(folder):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=packed(truth))
        pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
        delay, raw, clips = [(0, pcm, 0), *shifts(pcm, (.25, -.25))][i]
        assert not clips and core.sha(raw)[:16] == PINS[seed][i]
        words, rank, gap, err = select(root, d, raw, delay, v)
        print(seed, i, [len(errors(a.truth, w)) for w in words], rank, gap, err, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
