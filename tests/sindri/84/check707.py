"""Verify matched noise, delivery, and opposite-symbol disagreements on stored streams."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from scipy.signal import fftconvolve, firwin
from check703 import code, indices, rotations
from check706 import score


def measure(d, data):
    raw, combined, bad, ratio, clean = score(d/'eq.stream', data)
    x = np.fromfile(d/'eq.stream', dtype='<c8', count=11520)
    z = (x*np.tile(rotations(), 72)).reshape(288, 40)
    probe = np.sqrt(np.mean(abs(z[:, 20:]-1)**2))
    expected = np.ones((288, 20))
    for frame, word in ((286, 5), (287, 4)):
        for j in range(16):
            expected[frame, j] = (-1)**((word & (j % 8)).bit_count())
    corrected = np.sqrt(np.mean(abs(z[:, 20:]-expected)**2))
    b = np.unpackbits(np.frombuffer(data, dtype=np.uint8), bitorder='little')
    signs = 1-2*np.fromiter(code(b[:686]), dtype=int)
    u = z.ravel()[indices()[:1372]]*signs[:, None]
    rms = np.linalg.norm(u+1, axis=1)/2
    assert np.array_equal(clean, bad & (rms < .12))
    adaptive = bad & (rms < max(.12, 2*probe))
    adjusted = bad & (rms < max(.12, 2*corrected))
    return bad.sum(), ratio, clean.sum(), adaptive.sum(), adjusted.sum(), probe, corrected, sorted(rms[bad])


def audit(root, reader):
    fir = firwin(257, [300, 3300], fs=48000, pass_zero=False, window='hamming')
    region = slice(254520, 484920)
    totals = np.zeros((3, 2, 4), dtype=int)
    for seed, bit, shift in ((7070101, 2, -3), (7070102, 102, 3)):
        support = np.flatnonzero(list(code(i == bit for i in range(720))))
        assert len(support) == 10
        for twin in (0, 1):
            tx = root/str(seed)/str(twin)
            truth = bytearray(random.Random(seed).randbytes(300))
            truth[bit//8] ^= twin << (bit % 8)
            assert truth == (tx/'payload').read_bytes()
            src = (tx/'src.wav').read_bytes()
            x = np.frombuffer(src[44:], dtype='<i2').astype(float)
            if twin == 0:
                white = np.random.Generator(np.random.PCG64(seed+1000)).standard_normal(x.size)
                noise = fftconvolve(white, fir, mode='same')
                ref = fftconvolve(x, fir, mode='same')
                noise *= np.sqrt(np.mean(ref[region]**2)/np.mean(noise[region]**2))
            for gain in (1, 0, -1.25):
                altered = x.copy()
                for j in indices()[support[6:] if twin else support[:6]].flat:
                    center = 254520 + 20*j + shift
                    altered[center-16:center+16] *= gain
                signal = fftconvolve(altered, fir, mode='same')
                for k, db in enumerate((0, 24, 18)):
                    d = tx/f'{gain}_{db}'
                    wav = (d/'audio.wav').read_bytes()
                    assert wav[:44] == src[:44] and (d/'truth').read_bytes() == truth
                    y = np.frombuffer(wav[44:], dtype='<i2')
                    expected = signal + (noise/10**(db/20) if db else 0)
                    assert abs(y-expected/2).max() < .500001
                    data = (d/'plain.stream.bin').read_bytes()
                    assert len(data) == 300 and data == (d/'observe.stream.bin').read_bytes()
                    assert data == (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes()
                    wrong = int(gain < 0 and twin == 0)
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
                    n, ratio, fixed, adaptive, adjusted, probe, corrected, rms = measure(d, data)
                    stats = subprocess.check_output([reader.resolve(), d, d], text=True).split()
                    assert int(stats[0]) == n and abs(float(stats[1])-ratio) < 1e-6
                    totals[k, wrong] += [1, fixed >= 4, adaptive >= 4, adjusted >= 4]
                    print(seed, twin, gain, db, n, fixed, adaptive, adjusted, round(float(probe), 5), round(float(corrected), 5),
                          *[round(float(v), 5) for v in rms])
    print(totals.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path, sys.argv[1:]))
