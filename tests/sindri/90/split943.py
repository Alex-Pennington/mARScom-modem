"""Split whole-sample displacement from fractional resampling in 942."""
from hashlib import sha256
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import wave

import numpy as np

from factor942 import distorted, load, observe, packed, receive, render


def iq_bytes(modem, d, pcm):
    with wave.open(str(d/'x.wav'), 'wb') as f:
        f.setparams((1, 2, 48000, 0, 'NONE', 'NONE'))
        f.writeframes(pcm)
    modem.to_iq(str(d/'x.wav'), str(d/'x.cf32'))
    iq = (d/'x.cf32').read_bytes()
    assert len(iq) == 792240*2*8
    return iq


def errors(truth, raw):
    assert len(truth) == len(raw) == 240
    return {j for j in range(1920) if (truth[j//8]^raw[j//8]) & (1 << (j%8))}


def run(root, d, factors):
    assert sha256((root/'core.py').read_bytes()).hexdigest() == (
        '2354324ab8ecaeb9c663031332b39dc9a46ced3e185b98884c632ff48e6e4871')
    sys.path[:0] = [str(root), str(root/'third_party/m110-modem/test/harris')]
    import core
    import modem
    assert modem.RATE == 96000 and modem.OFFSET == 10000
    for seed in (9400101, 9400102):
        a = SimpleNamespace(seed=seed, sigma=30000, truth=Random(seed).randbytes(240))
        prev = {}
        for label in ('base', 'delay'):
            bits, v = load(factors/f'{seed}-{label}')
            assert packed(bits) == a.truth
            prev[label] = errors(a.truth, packed(observe(v, 1920)[0]))
        assert not prev['base'] and len(prev['delay']) == (12 if seed == 9400101 else 6)
        for kind, pcm in core.signals(render(root, d, a.truth, ()), a):
            if kind == 'pure':
                continue
            assert pcm[-10:] == bytes(10)
            whole = bytes(10)+pcm[:-10]
            assert whole[10:]+bytes(10) == pcm
            quarter = distorted(pcm, .25, 0).tobytes()
            base = iq_bytes(modem, d, pcm)
            for arm, iq in [('whole', iq_bytes(modem, d, whole)),
                            ('quarter', iq_bytes(modem, d, quarter)),
                            ('iq', bytes(80)+base[:-80])]:
                assert len(iq) == len(base)
                _, f, raw, _ = receive(root/'rx', d, iq)
                bad = errors(a.truth, raw)
                print(seed, kind, arm, f['success'], f['eom'], f['start_s'], f['end_s'],
                      len(bad), len(bad & prev['delay']), sorted(bad), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp), Path(sys.argv[2]))
