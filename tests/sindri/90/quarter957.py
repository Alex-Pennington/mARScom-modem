"""Observe the previously missing soft inputs for 944/945 and grade 956."""
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from challenge956 import build as decoder, compare
from fourier944 import errors, iq_bytes, receive, render, shifts
from native940 import build, observe, packed
from metric916 import read
from swap946 import ERRORS

PINS = {
    9400101: ('235235ff3526f570', '13017a72360ba81b', '83e00988076402cd'),
    9400102: ('4098ff6e29cd5a16', '14cc64f8c53f46f7', '4b1f1427262467c9'),
    9450101: ('3b25f3d9f6255e74', 'f56cad9a22966c10', 'e3cb1ed24478e7d2'),
    9450102: ('531b7384f58d1557', '23a1a64129946634', '93caa68250b404d8'),
}
COMMON = [639, 640, 641, 642, 647, 648, 651, 652, 653, 655, 657]
BAD = {
    9400101: ([], ERRORS[9400101], []),
    9400102: ([], ERRORS[9400102], [673, 675, 677, 680, 681, 683, 684, 686, 687]),
    9450101: ([], [], []),
    9450102: (COMMON, COMMON, [637, 638, 639, 642, 644, 645, 646, 647, 651, 654, 655, 658, 659, 661, 662]),
}


def vectors(root, d, factors, cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = build(root, d)
    for seed, pins in PINS.items():
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
        for i, (_, signal, clips) in enumerate([(0, pcm, 0), *shifts(pcm, (.25, -.25))]):
            assert clips == 0 and core.sha(signal)[:16] == pins[i]
            if i == 0 and seed in ERRORS:
                bits, v = read(factors, f'{seed}-base')
                assert packed(bits) == a.truth
            else:
                _, f, raw, log = receive(exe, d, iq_bytes(modem, d, signal))
                assert f['success'] == f['eom'] == '1'
                assert (f['start_s'], f['end_s']) == ('0.505', '16.505')
                event, = [s.split() for s in log.splitlines() if s.startswith('S920 ')]
                v = list(map(int, event[1:]))
                assert len(v) == 4680 and packed(observe(v, 1920)[0]) == raw
            assert sorted(errors(a.truth, packed(observe(v, 1920)[0]))) == BAD[seed][i]
            with (cache/f'{seed}-{i}').open('xb') as fp:
                fp.write(a.truth+bytes(x & 255 for x in v))
            print(seed, i, 'matched', flush=True)


def run(root, d, factors, cache):
    vectors(root, d, factors, cache)
    exe = decoder(root, d)
    for seed in PINS:
        for i, j in combinations(range(3), 2):
            truth, a = read(cache, f'{seed}-{i}')
            ref, b = read(cache, f'{seed}-{j}')
            assert ref == truth
            print(seed, i, j, len(set(BAD[seed][i]) & set(BAD[seed][j])), end=' ')
            compare(exe, truth, a, b)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]), Path(sys.argv[3]))
