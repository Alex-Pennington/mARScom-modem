"""Frozen 967 on disjoint seed pairs. Optional scratch cache outside Git."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from quarter957 import build, errors, iq_bytes, observe, packed, receive, render, shifts
from three967 import select


def run(root, d, cache):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = build(root, d)
    for seed in (9680101, 9680102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
        for i, (delay, raw, clips) in enumerate([(0, pcm, 0), *shifts(pcm, (.25, -.25))]):
            assert not clips
            iq = iq_bytes(modem, d, raw)
            stock, f, payload, _ = receive(root/'rx', d, iq)
            out, _, other, log = receive(exe, d, iq)
            assert stock == out and payload == other
            print(seed, i, core.sha(raw)[:16], f['success'], f['eom'], end=' ')
            if f['success'] != '1' or f['eom'] != '1':
                print('no delivery', flush=True)
                continue
            event, = [s.split() for s in log.splitlines() if s.startswith('S920 ')]
            v = list(map(int, event[1:]))
            assert len(v) == 4680 and packed(observe(v, 1920)[0]) == payload
            with (cache/f'{seed}-{i}').open('xb') as fp:
                fp.write(a.truth + bytes(x & 255 for x in v))
            words, rank, gap, err = select(root, d, raw, delay, v[:3840])
            print(len(errors(a.truth, payload)), [len(errors(a.truth, w)) for w in words],
                  rank, gap, err, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
