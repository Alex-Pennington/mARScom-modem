"""Independent fractional delay on an odd, zero-padded transform grid."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np

from split943 import errors, iq_bytes, load, observe, packed, receive, render


def shifts(pcm, delays):
    original = np.frombuffer(pcm, dtype='<i2').astype(float)
    # 3**13 samples. An odd grid avoids a self-conjugate Nyquist bin.
    n = 3**13
    pad = (n-len(original))//2
    assert pad > 300000
    z = np.zeros(n)
    z[pad:pad+len(original)] = original
    spec = np.fft.rfft(z)
    for delay in delays:
        phase = np.exp(-2j*np.pi*delay*np.fft.rfftfreq(n))
        shifted = np.fft.irfft(spec*phase, n)
        restored = np.fft.irfft(np.fft.rfft(shifted)*phase.conj(), n)
        assert np.max(np.abs(restored-z)) < 1.e-7
        rounded = np.rint(shifted[pad:pad+len(original)])
        clips = np.count_nonzero((rounded < -32768) | (rounded > 32767))
        yield delay, rounded.clip(-32768, 32767).astype('<i2').tobytes(), clips


def run(root, d, factors):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    for seed in (9400101, 9400102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        bits, v = load(factors/f'{seed}-delay')
        assert packed(bits) == a.truth
        previous = errors(a.truth, packed(observe(v, 1920)[0]))
        for kind, pcm in core.signals(render(root, d, a.truth, ()), a):
            if kind == 'pure':
                continue
            for delay, shifted, clips in shifts(pcm, (.25, -.25)):
                _, f, raw, _ = receive(root/'rx', d, iq_bytes(modem, d, shifted))
                bad = errors(a.truth, raw)
                print(seed, kind, delay, core.sha(shifted)[:16], clips, f['success'],
                      f['eom'], f['start_s'], f['end_s'], len(bad),
                      len(previous & bad), sorted(bad), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
