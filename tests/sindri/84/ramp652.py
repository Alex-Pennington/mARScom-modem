"""Frozen 652 phase turns. Write only to a fresh local directory outside Git."""
import json
from pathlib import Path
import random
import subprocess
import sys

import numpy as np

from native651 import TURN, CUT, MARK, bits, scan, require, score, build

PAIRS = ((6520101, 100), (6520102, 178))


def variants(x):
    # Periodic analytic signal. Preserve DC and Nyquist, double positive frequencies.
    n = len(x)
    z = np.fft.fft(x)
    z[1:(n+1)//2] *= 2
    z[n//2+1:] = 0
    analytic = np.fft.ifft(z)
    require(np.max(np.abs(analytic.real-x)) < 1e-6, 'FFT mismatch')
    yield 'intact', x
    step = x.copy()
    require(x.min() > -32768, 'step overflow')
    step[TURN:] *= -1
    yield 'step', step
    for frames in (1, 8):
        width = frames*800
        t = np.arange(width)/width
        envelope = 1 - 0.7*np.sin(np.pi*t)**2
        for label, angle in [('dip', 0), ('turn', np.pi), ('quarter', np.pi/2)]:
            if label == 'quarter' and frames != 1:
                continue
            y = x.astype(float)
            y[TURN:] = (analytic[TURN:]*np.exp(1j*angle)).real
            y[TURN:TURN+width] = envelope*(analytic[TURN:TURN+width]*np.exp(1j*angle*t)).real
            y = np.rint(y)
            require(y.min() >= -32768 and y.max() <= 32767, 'clipping')
            yield label+str(frames), y.astype('<i2')


def run(src, out):
    require(sys.byteorder == 'little' and __debug__, 'platform')
    out.mkdir()
    stock = out/'stock'
    build(src, out, stock)
    seen = set()
    for seed, offset in PAIRS:
        truth = bytearray(random.Random(seed).randbytes(300))
        truth[offset:offset+4] = bytes.fromhex('2d595ab2')
        require(scan(bits(truth)+MARK) == 2400 and
                scan(bits(bytes(v ^ 255 for v in truth))) == offset*8, 'marker identity')
        srcfile = out/str(seed)
        srcfile.write_bytes(truth)
        wave = srcfile.with_suffix('.wav')
        subprocess.run([stock/'tx', '--mode', '150L', '--lead', '0.5', '--tail', '1.0',
                        srcfile, wave], check=True, capture_output=True)
        raw = wave.read_bytes()
        require(raw[36:40] == b'data' and int.from_bytes(raw[24:28], 'little') == 48000, 'header')
        x = np.frombuffer(raw[44:], dtype='<i2')
        require(len(x) > CUT > TURN+6400, 'cut')
        for label, y in variants(x):
            require(np.array_equal(y[:TURN], x[:TURN]), 'lead')
            key = f'{seed}-{label}'
            root = out/key
            root.mkdir()
            for name, pcm in (('full', raw[:44]+y.tobytes()), ('cut', y[:CUT].tobytes())):
                r = score(out, stock, key, name, pcm, truth)
                d = root/name
                lines = (d/'observe.log').read_text().splitlines()
                summary, = [line for line in lines if line.startswith('file=')]
                fields = dict(tok.split('=', 1) for tok in summary.split())
                blocks = [dict(tok.split('=', 1) for tok in line.split()[2:])
                          for line in lines if line.startswith('  block ')]
                require(len(blocks) == len(r['blocks']), 'block count')
                r.update(seed=seed, arm=label, marker_byte=offset,
                         events=[[int(b['last']), int(b['eom'])] for b in blocks])
                messages = []
                for side in ('whole', 'stream'):
                    b = (d/f'plain.{side}.bin').read_bytes()
                    messages.append(b)
                    r[side].update(eom=int(fields[side+'_eom']), extra=max(0, len(b)-len(truth)))
                r['paths_equal'] = messages[0] == messages[1]
                require(r['pcm'] not in seen, 'duplicate waveform')
                seen.add(r['pcm'])
                if label == 'intact' and name == 'full':
                    require(all(r[s]['exact'] and r[s]['ok'] for s in ('whole','stream')), 'intact')
                print(json.dumps(r), flush=True)
            require((root/'full/audio.wav').read_bytes()[44:44+2*CUT] ==
                    (root/'cut/audio.pcm').read_bytes(), 'cut provenance')
    require(len(seen) == 28, 'inventory')


if __name__ == '__main__':
    run(*(Path(p).resolve() for p in sys.argv[1:]))
