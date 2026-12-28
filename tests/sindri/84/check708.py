"""Check the four-count boundary and test ranking independent of hard sign."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from scipy.signal import fftconvolve, firwin
from check703 import code, indices, rotations
from check707 import measure


def rank(d, data):
    z = np.fromfile(d/'eq.stream', dtype='<c8', count=11520)*np.tile(rotations(), 72)
    b = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')
    signs = 1-2*np.fromiter(code(b[:686]), dtype=int)
    u = z[indices()[:1372]]*signs[:, None]
    # Rank departures from the nearest BPSK point, including agreements.
    rms = np.sqrt(np.mean((abs(u.real)-1)**2+u.imag**2, axis=1))
    return np.argsort(-rms)[:10], np.count_nonzero(rms > .2)


def audit(root, reader):
    fir = firwin(257, [300, 3300], fs=48000, pass_zero=False, window='hamming')
    totals = np.zeros((2, 3), dtype=int)
    for seed, bit in ((7080101, 2), (7080102, 102)):
        r = root/str(seed)
        support = np.flatnonzero(list(code(i == bit for i in range(720))))
        assert len(support) == 10
        for twin, cases in enumerate((['0_1', '7_-1', '7_0', '10_-1', '10_0'],
                                      ['0_1', '3_-1', '3_0'])):
            tx = r/str(twin)
            truth = bytearray(random.Random(seed).randbytes(300))
            truth[bit//8] ^= twin << (bit % 8)
            assert truth == (tx/'payload').read_bytes()
            src = (tx/'src.wav').read_bytes()
            for name in cases:
                d = tx/name
                n, g = map(int, name.split('_'))
                changed = support[10-n:] if twin else support[:n]
                x = np.frombuffer(src[44:], dtype='<i2').astype(float)
                for j in indices()[changed].flat:
                    center = 254520+20*j
                    x[center-10:center+10] *= g
                wav = (d/'audio.wav').read_bytes()
                assert wav[:44] == src[:44] and (d/'truth').read_bytes() == truth
                y = np.frombuffer(wav[44:], dtype='<i2')
                assert abs(y-fftconvolve(x/2, fir, mode='same')).max() < .500001
                data = (d/'plain.stream.bin').read_bytes()
                assert len(data) == 300 and data == (d/'observe.stream.bin').read_bytes()
                assert data == (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes()
                wrong = int(g < 0 and n >= 7)
                errors = [j for j in range(2400) if (data[j//8]^truth[j//8]) >> (j % 8) & 1]
                assert errors == ([bit] if wrong else [])
                lines = (d/'observe.log').read_text().splitlines()
                assert any(' stream_ok=1 ' in l and ' stream_eom=1 ' in l for l in lines)
                assert not any(l.startswith('FALLBACK646') for l in lines)
                assert [l.split()[1] for l in lines if l.startswith('SEQ645 ')][-1] == '1'
                blocks = [l for l in lines if l.startswith('  block ')]
                assert len(blocks) == 4 and all(' pass=1 ' in l for l in blocks)
                assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
                assert int(next(l.split()[1] for l in lines if l.startswith('FINISH646 '))) > 0
                bad, ratio, _, _, adjusted, *_ = measure(d, data)
                stats = subprocess.check_output([reader.resolve(), d, d], text=True).split()
                assert bad == int(stats[0]) and abs(ratio-float(stats[1])) < 1e-6
                top, count = rank(d, data)
                totals[wrong] += [1, adjusted >= 4, count >= 7]
                print(seed, twin, name, wrong, bad, adjusted, count, len(set(top) & set(changed)))
        for a, b in [('7_-1', '3_-1'), ('10_-1', '0_1')]:
            x, y = r/'0'/a, r/'1'/b
            assert (x/'audio.wav').read_bytes() != (y/'audio.wav').read_bytes()
            assert (x/'eq.stream').read_bytes() != (y/'eq.stream').read_bytes()
            assert (x/'plain.stream.bin').read_bytes() == (y/'plain.stream.bin').read_bytes()
            stats = subprocess.check_output([reader.resolve(), x, y], text=True).split()
            assert stats[6:] == ['0', '0']
            print(seed, a, b, *stats)
    print(totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path, sys.argv[1:]))
