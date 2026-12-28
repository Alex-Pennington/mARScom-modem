"""Independent targets with permuted copy groups. Evaluate frozen 711 rankings."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from band704 import bits, MARK, scan, require, FIR, STEP, decode
from direction711 import indices, supports, predict


def run(stock, tools, root):
    root.mkdir()
    for seed, bit in ((7110101, 251), (7110102, 411)):
        rows = indices()[supports()[bit]].copy()
        random.Random(seed+1000).shuffle(order := list(range(10)))
        rows = rows[order]
        require(np.diff(np.sort(rows.ravel())).min() > 1, 'overlap')
        for twin in (0, 1):
            truth = bytearray(random.Random(seed).randbytes(300))
            truth[bit//8] ^= twin << (bit % 8)
            require(scan(bits(truth)+MARK) == 2400 and
                    scan(bits(bytes(x ^ 255 for x in truth))) == -1, 'marker')
            tx = root/str(seed)/str(twin)
            tx.mkdir(parents=True)
            (tx/'payload').write_bytes(truth)
            subprocess.run([stock/'tx', '--mode', '150L', '--lead', '0.5', '--tail', '1.0',
                            tx/'payload', tx/'src.wav'], capture_output=True, check=True)
            wav = (tx/'src.wav').read_bytes()
            for shift, gain in [(0, 1)] + [(s, g) for s in (-3, 3) for g in (0, -1.25)]:
                d = tx/f'{shift}_{gain}'
                d.mkdir()
                x = np.frombuffer(wav[44:], dtype='<i2').astype(float)
                for j in (rows[6:] if twin else rows[:6]).flat:
                    center = STEP + 20*j + shift
                    x[center-16:center+16] *= gain
                y = np.rint(.5*np.convolve(x, FIR, mode='same'))
                require(y.min() >= -32768 and y.max() < 32768, 'clipping')
                audio = d/'audio.wav'
                audio.write_bytes(wav[:44]+y.astype('<i2').tobytes())
                (d/'truth').write_bytes(truth)
                a = decode(tools/'baseline', d, audio, 'plain')
                b = decode(tools/'stream', d, audio, 'observe')
                data = (d/'plain.stream.bin').read_bytes()
                require(a == b and data == (d/'plain.cat').read_bytes() ==
                        (d/'observe.cat').read_bytes() and len(data) == 300, 'parity')
                scores, tilt = predict(d/'eq.stream', data)
                errors = [i for i in range(2400) if (truth[i//8]^data[i//8]) >> (i%8) & 1]
                print(seed, bit, twin, shift, gain, a[1]['stream_ok'], a[1]['stream_eom'],
                      errors, round(float(tilt[bit]), 5),
                      *[f'{i}@{v:.5f}/{int(s)}' for i, v, s in scores], flush=True)


if __name__ == '__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
