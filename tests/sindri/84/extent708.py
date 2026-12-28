"""Extend the 705 nested one-bit disturbance toward a complete competing path."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from band704 import bits, MARK, scan, table, require, FIR, STEP, decode


def run(stock, tools, reader, out):
    out.mkdir()
    masks = table(reader)
    for seed, bit in ((7080101, 2), (7080102, 102)):
        for twin in (0, 1):
            truth = bytearray(random.Random(seed).randbytes(300))
            truth[bit//8] ^= twin << (bit % 8)
            require(scan(bits(truth)+MARK) == 2400 and
                    scan(bits(bytes(x ^ 255 for x in truth))) == -1, 'marker')
            tx = out/str(seed)/str(twin)
            tx.mkdir(parents=True)
            (tx/'payload').write_bytes(truth)
            subprocess.run([stock/'tx', '--mode', '150L', '--lead', '0.5', '--tail', '1.0',
                            tx/'payload', tx/'src.wav'], capture_output=True, check=True)
            wav = (tx/'src.wav').read_bytes()
            # The intact twin already covers the complement of ten, including its mute.
            counts = (3,) if twin else (7, 10)
            for n, gain in [(0, 1)] + [(n, g) for n in counts for g in (-1, 0)]:
                d = tx/f'{n}_{gain}'
                d.mkdir()
                x = np.frombuffer(wav[44:], dtype='<i2').astype(float)
                positions = masks[bit][40-4*n:] if twin else masks[bit][:4*n]
                for j in positions:
                    center = STEP + 20*j
                    x[center-10:center+10] *= gain
                y = np.rint(.5*np.convolve(x, FIR, mode='same'))
                require(y.min() >= -32768 and y.max() < 32768, 'clipping')
                audio = d/'audio.wav'
                audio.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                a = decode(tools/'baseline', d, audio, 'plain')
                b = decode(tools/'stream', d, audio, 'observe')
                require(a == b and (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes(), 'parity')
                print(seed, bit, twin, n, gain, a[1]['stream_ok'], len(a[-1][1]),
                      a[-1][1] == truth, *table(reader, d)[bit], flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
