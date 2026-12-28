"""Matched noise on 150L twins. Keep the 706 score fixed and outside the receiver."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from band704 import bits, MARK, scan, table, require, FIR, STEP, decode


def run(stock, tools, reader, out):
    out.mkdir()
    masks = table(reader)
    for seed, bit, shift in ((7070101, 2, -3), (7070102, 102, 3)):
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
            src = np.frombuffer(wav[44:], dtype='<i2').astype(float)
            if twin == 0:
                region = slice(STEP, STEP+11520*20)
                noise = np.convolve(np.random.default_rng(seed+1000).standard_normal(len(src)), FIR, 'same')
                ref = np.convolve(src, FIR, 'same')[region]
                noise *= np.linalg.norm(ref)/np.linalg.norm(noise[region])
            positions = masks[bit][24:] if twin else masks[bit][:24]
            for gain in (1, 0, -1.25):
                x = src.copy()
                for j in positions:
                    center = STEP + 20*j + shift
                    x[center-16:center+16] *= gain
                filtered = np.convolve(x, FIR, 'same')
                for db in (0, 24, 18):
                    d = tx/f'{gain}_{db}'
                    d.mkdir()
                    y = np.rint(.5*(filtered + noise*(10**(-db/20) if db else 0)))
                    require(y.min() >= -32768 and y.max() < 32768, 'clipping')
                    audio = d/'audio.wav'
                    audio.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                    (d/'truth').write_bytes(truth)
                    a = decode(tools/'baseline', d, audio, 'plain')
                    b = decode(tools/'stream', d, audio, 'observe')
                    require(a == b and (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes(), 'parity')
                    print(seed, bit, twin, gain, db, a[1]['stream_ok'], len(a[-1][1]),
                          a[-1][1] == truth, *table(reader, d)[bit], flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
