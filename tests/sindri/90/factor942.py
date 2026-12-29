"""Separate cubic delay from clock effects on the three 940 noisy signals."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

import numpy as np

from count941 import best, histogram, load, metric
from native940 import PINS, build, distorted, observe, packed, receive, render


def measure(truth, v):
    emitted, _, _ = observe(v, 1920)
    bad = sum(a != b for a, b in zip(emitted, truth, strict=True))
    ref = metric(truth, v[:3840])
    h = histogram(v[:3840], ref)
    top = best(v[:3840])
    assert min(h) == top[0]
    assert sum(x <= ref for x in top) == min(8, h.total())
    return bad, h.total()-h[ref]+1, h.total(), top[0]-ref


def run(root, d, fresh, clock, cache=None):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = build(root, d)
    for seed in (9240101, 9400101, 9400102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        pcm = dict(core.signals(render(root, d, a.truth, ()), a))['noise']
        if seed in PINS:
            assert core.sha(pcm) == PINS[seed]
        truth, joint = load(clock/f'{seed}-noise')
        assert packed(truth) == a.truth
        for label, delay, ppm in [('base', 0, 0), ('delay', 5.25, 0), ('clock', 0, -17.5)]:
            if seed == 9240101 and label == 'base':
                ref, v = load(fresh/f'{seed}-noise')
                assert truth == ref
            else:
                z = distorted(pcm, delay, ppm) if delay or ppm else np.frombuffer(pcm, dtype='<i2')
                with wave.open(str(d/'input.wav'), 'wb') as f:
                    f.setparams((1, 2, 48000, 0, 'NONE', 'NONE'))
                    f.writeframes(z.tobytes())
                modem.to_iq(str(d/'input.wav'), str(d/'input.cf32'))
                iq = (d/'input.cf32').read_bytes()
                stock, f, raw, _ = receive(root/'rx', d, iq)
                out, _, _, log = receive(exe, d, iq)
                print(seed, label, core.sha(z.tobytes())[:16], f['success'], f['eom'],
                      len(raw), f['start_s'], f['end_s'], flush=True)
                assert stock == out and len(raw) == 240
                event, = [s.split() for s in log.splitlines() if s.startswith('S920 ')]
                v = list(map(int, event[1:]))
                assert len(v) == 4680 and packed(observe(v, 1920)[0]) == raw
                if cache:
                    with (cache/f'{seed}-{label}').open('xb') as fp:
                        fp.write(a.truth+bytes(x & 255 for x in v))
            print(seed, label, measure(truth, v), flush=True)
        print(seed, 'joint', measure(truth, joint), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]), Path(sys.argv[3]),
            Path(sys.argv[4]) if len(sys.argv) == 5 else None)
