"""Oracle context intervention for four-way PCM scores. No delivery."""
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from local981 import build, cases, choose, delta, read, select, signal, verify

PINS = {'9240101-clock':'7fe366f4df55d891', '9240101-noise':'0d1e9a319f644d85',
        '9680101-0':'5f7ee5f548762ab9', '9680101-1':'4a586aad5f2415e0'}


def fixtures(root, d, dirs):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path.insert(0, str(root))
    import core
    exe = build(root, d)
    seen = set()
    for folder, key in cases(*dirs):
        if key not in PINS:
            continue
        truth, v = read(folder, key)
        (early, _), = verify(exe, truth, [v], False)
        y, delay, ppm, digest = signal(core, root, d, key, truth)
        assert digest == PINS[key]
        seen.add(key)
        for j in select(v, early):
            yield key, y, delay, ppm, truth, early, j
    assert seen == set(PINS)


def patch(early, truth, j, before, after):
    word = early.copy()
    lo, hi = max(0,j-before), min(j+2+after,len(truth))
    word[lo:j] = truth[lo:j]
    word[j+2:hi] = truth[j+2:hi]
    assert word[j:j+2] == early[j:j+2]
    return word


def run(root, d, dirs):
    total = 0
    for key, y, delay, ppm, truth, early, j in fixtures(root, d, dirs):
        ref = 2*(early[j]^truth[j])+(early[j+1]^truth[j+1])
        results = []
        for width in (6,1920):
            word = patch(early, truth, j, width, width)
            _, pick, gap, lag, rate = choose(root, d, y, word, j)
            err = max(abs(lag-delay+(rate-ppm)*t*1e-6) for t in (0,len(y)-1))
            results.append((len(delta(word,early)), pick, gap, round(err,6)))
        print(key, j, ref, *results, flush=True)
        total += 1
    assert total == 11


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), list(map(Path, sys.argv[2:])))
