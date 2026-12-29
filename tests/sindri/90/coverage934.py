"""Check availability of the correct 150S payload before waveform ranking."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import wave

import numpy as np

from fresh924 import build, receive, sources
from full933 import cost
from support929 import observe
from wave932 import render


def packed(bits):
    return np.packbits(bits, bitorder='little').tobytes()


def run(root, d, cache=None):
    observer = build(root, d)
    for seed in (9340101, 9340102):
        for label, truth, iq in sources(root, d, seed):
            stock, f, raw, _ = receive(root/'rx', d, iq)
            out, _, _, log = receive(observer, d, iq)
            assert stock == out
            events = [s.split() for s in log.splitlines() if s.startswith(('F920 ', 'S920 '))]
            assert [s[0] for s in events] == ['F920', 'S920']
            assert int(events[0][2]) == 36959
            v = list(map(int, events[1][1:]))
            assert len(v) == 4680
            emitted, final, mask = observe(v, 1920)
            assert packed(emitted) == raw
            if cache:
                with (cache/f'{seed}-{label}').open('xb') as fp:
                    fp.write(truth+bytes(x & 255 for x in v))

            # Score only distinct paths, with no reference bytes in the fit.
            delta = None
            if emitted != final:
                with wave.open(str(d/'input.wav'), 'rb') as fpcm:
                    y = np.frombuffer(fpcm.readframes(fpcm.getnframes()), dtype='<i2').astype(float)
                scores = []
                for path in (emitted, final):
                    x = np.frombuffer(render(root, d, packed(path), ()), dtype='<i2').astype(float)
                    scores.append(cost(y, x, len(y)))
                delta = round(scores[1]-scores[0])

            def errors(bits):
                return [j for j, b in enumerate(bits) if b != ((truth[j//8] >> (j%8)) & 1)]

            print(seed, label, f['success'], f['eom'], len(raw), f['block_quality_min_db'],
                  errors(emitted), errors(final), len(mask), delta, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp),
            Path(sys.argv[2]).resolve() if len(sys.argv) == 3 else None)
