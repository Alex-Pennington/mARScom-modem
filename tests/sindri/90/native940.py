"""Clock error before stock 150S playback. Grade fixed two-word lists offline."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

import numpy as np
from scipy.ndimage import map_coordinates

from coverage934 import build, observe, packed, receive, render
from list935 import prefixes
from slope939 import anchors, estimate, score
from wave932 import PINS


def distorted(pcm, delay, ppm):
    y = np.frombuffer(pcm, dtype='<i2').astype(float)
    at = (np.arange(len(y))-delay)/(1+ppm*1e-6)
    z = map_coordinates(y, [at], order=3, mode='constant', cval=0.)
    return np.clip(np.rint(z), -32768, 32767).astype('<i2')


def run(root, d, cache=None):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    exe = build(root, d)
    delay, ppm = 5.25, -17.5
    for seed in (9240101, 9400101, 9400102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        for kind, pcm in core.signals(render(root, d, a.truth, ()), a):
            if kind == 'pure':
                continue
            if kind == 'noise' and seed in PINS:
                assert core.sha(pcm) == PINS[seed]
            z = distorted(pcm, delay, ppm)
            with wave.open(str(d/'input.wav'), 'wb') as f:
                f.setparams((1, 2, 48000, 0, 'NONE', 'NONE'))
                f.writeframes(z.tobytes())
            modem.to_iq(str(d/'input.wav'), str(d/'input.cf32'))
            iq = (d/'input.cf32').read_bytes()
            stock, f, raw, _ = receive(root/'rx', d, iq)
            out, _, _, log = receive(exe, d, iq)
            assert stock == out
            events = [s.split() for s in log.splitlines() if s.startswith('S920 ')]
            print(seed, kind, core.sha(z.tobytes())[:16], f['success'], f['eom'],
                  len(raw), len(events), flush=True)
            if len(events) != 1 or len(raw) != 240:
                print('unassessed', flush=True)
                continue
            v = list(map(int, events[0][1:]))
            emitted, _, _ = observe(v, 1920)
            assert packed(emitted) == raw
            if cache:
                with (cache/f'{seed}-{kind}').open('xb') as fp:
                    fp.write(a.truth+bytes(x & 255 for x in v))
            words = [w.to_bytes(240, 'little') for _, w in prefixes(v, k=2)]
            if len(words) != 2:
                print('boundary tie', len(words), flush=True)
                continue
            xs = [np.frombuffer(render(root, d, w, ()), dtype='<i2').astype(float)
                  for w in words]
            y = z.astype(float)
            lag, rate = estimate(y, anchors(xs))
            delta = score(y, xs, lag, rate)
            err = max(abs(lag-delay+(rate-ppm)*1e-6*t) for t in (0, len(z)-1))
            errors = [sum((b^r).bit_count() for b, r in zip(w, a.truth, strict=True))
                      for w in [raw, *words]]
            print('stock/list errors', errors, 'second minus first', round(delta),
                  'max error', round(err, 6), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp),
            Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else None)
