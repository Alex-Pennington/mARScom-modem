"""Matched PCM, four possible bit pairs, fixed surrounding emitted word."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from split979 import build, cases, delta, read, select, verify
from native940 import distorted, packed, render
from fourier944 import shifts
from slope939 import anchors, estimate, impair, cost


def signal(core, root, d, key, truth):
    s, kind = key.split('-')
    seed = int(s)
    a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
    assert packed(truth) == a.truth
    pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
    if kind in ('clock', 'noise'):
        delay = 5.25 if kind == 'noise' else 0
        ppm = -17.5
        raw = distorted(pcm, delay, ppm).tobytes()
    else:
        delay, ppm = (0,.25,-.25)[int(kind)], 0
        raw = pcm
        if delay:
            _, raw, clips = next(shifts(pcm, (delay,)))
            assert not clips
    return np.frombuffer(raw, dtype='<i2').astype(float), delay, ppm, core.sha(raw)[:16]


def score(y, templates):
    for pair in combinations(templates, 2):
        assert [s for s,_ in anchors(pair)] == [24000,744000]
    windows = [(s,np.mean([x[s:s+4800] for x in templates], axis=0))
               for s in (24000,744000)]
    lag, rate = estimate(y, windows)
    scores = [cost(y[32:-32], impair(x, lag, rate)[32:-32], len(y)) for x in templates]
    order = sorted(range(len(scores)), key=scores.__getitem__)
    return order[0], round(scores[order[1]]-scores[order[0]]), lag, rate


def choose(root, d, y, early, j):
    ids = [(), (j+1,), (j,), (j,j+1)]
    base = packed(early)
    templates = [np.frombuffer(render(root, d, base, sites), dtype='<i2').astype(float)
                 for sites in ids]
    pick, margin, lag, rate = score(y, templates)
    assert margin > 0
    return ids[pick], pick, margin, lag, rate


def run(root, d, dirs):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    exe = build(root, d)
    count = 0
    for folder, key in cases(*dirs):
        truth, v = read(folder, key)
        (early, _), = verify(exe, truth, [v], False)
        idx = select(v, early)
        if idx:
            y, delay, ppm, digest = signal(core, root, d, key, truth)
            print(key, digest)
        new = early.copy()
        assert all(b-a>1 for a,b in zip(idx, idx[1:]))
        for j in idx:
            sites, pick, margin, lag, rate = choose(root, d, y, early, j)
            for pos in sites:
                new[pos] ^= 1
            ref = 2*(early[j]^truth[j])+(early[j+1]^truth[j+1])
            err = max(abs(lag-delay+(rate-ppm)*t*1e-6) for t in (0,len(y)-1))
            print(j, ref, pick, margin, round(err,6), flush=True)
            count += 1
        a, b = set(delta(early, truth)), set(delta(new, truth))
        print('total',key,len(a),len(b),len(a-b),len(b-a))
    assert count == 11


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path, sys.argv[2:])))
