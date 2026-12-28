"""Check PCM and release events, then compare 705 projections with copy residuals."""
from pathlib import Path
import random
import subprocess
import sys
import numpy as np
from scipy.signal import fftconvolve, firwin
from check703 import code, indices, rotations


def score(eq, delivered):
    # No reference payload, treatment, or target index enters the score.
    x = np.fromfile(eq, dtype='<c8', count=11520)
    rot = np.tile(rotations(), 72)
    probe = np.arange(len(x)) % 40 >= 20
    ref = np.round(rot[probe].conj(), 3)
    snr = np.mean(abs(ref)**2)/(np.mean(abs(x[probe]-ref)**2)+1e-10)
    z = (x*rot)[indices()]
    raw = np.clip(z.real*25.4*snr, -127, 127).astype(int)
    combined = np.clip(raw.sum(axis=1), -127, 127)
    b = np.unpackbits(np.frombuffer(delivered, dtype=np.uint8), bitorder='little')[:686]
    sign = 1-2*np.array(list(code(b)))
    u = z[:len(sign)]*sign[:, None]
    bad = sign*combined[:len(sign)] < 0
    ratio = -u[bad].real.mean()/u[~bad].real.mean() if bad.any() else 0.
    rms = np.sqrt(np.mean(abs(u+1)**2, axis=1))
    clean = bad & (rms < .12)
    return raw, combined, bad, ratio, clean


def audit(root, reader):
    fir = firwin(257, [300, 3300], fs=48000, pass_zero=False, window='hamming')
    tally = np.zeros((2, 3), dtype=int)
    for seed, bit in ((7060101, 2), (7060102, 102)):
        support = np.flatnonzero(list(code(i == bit for i in range(720))))
        assert len(support) == 10
        for name in ('0_100', '-3_0', '3_0', '-3_-100', '-3_-125', '3_-100', '3_-125'):
            shift, gain = map(int, name.split('_'))
            dirs = [root/str(seed)/str(i)/name for i in range(2)]
            events = subprocess.check_output([reader.resolve(), *dirs], text=True).split()
            assert len(events) == 8
            arrays, values, counts = [], [], []
            for i, d in enumerate(dirs):
                truth = bytearray(random.Random(seed).randbytes(300))
                truth[bit//8] ^= i << (bit % 8)
                assert truth == (d/'truth').read_bytes() == (d.parent/'payload').read_bytes()
                src = (d.parent/'src.wav').read_bytes()
                wav = (d/'audio.wav').read_bytes()
                assert src[:44] == wav[:44]
                x = np.frombuffer(src[44:], dtype='<i2').astype(float)
                jj = np.sort(indices()[support[6:] if i else support[:6]].ravel())
                assert np.min(np.diff(jj))*20 >= 32
                for j in jj:
                    center = 254520 + 20*j + shift
                    x[center-16:center+16] *= gain/100
                y = np.frombuffer(wav[44:], dtype='<i2')
                assert np.max(abs(y-fftconvolve(x/2, fir, mode='same'))) < .500001
                data = (d/'plain.stream.bin').read_bytes()
                assert len(data) == 300 and data == (d/'observe.stream.bin').read_bytes()
                assert data == (d/'plain.cat').read_bytes() == (d/'observe.cat').read_bytes()
                wrong = gain < 0 and i == 0
                errors = [k for k in range(2400) if (data[k//8]^truth[k//8]) >> (k % 8) & 1]
                assert errors == ([bit] if wrong else [])
                lines = (d/'observe.log').read_text().splitlines()
                assert any(' stream_ok=1 ' in l and ' stream_eom=1 ' in l for l in lines)
                assert not any(l.startswith('FALLBACK646') for l in lines)
                assert [l.split()[1] for l in lines if l.startswith('SEQ645 ')][-1] == '1'
                blocks = [l for l in lines if l.startswith('  block ')]
                assert len(blocks) == 4 and all(' pass=1 ' in l for l in blocks)
                assert 'at=15.040 bytes=90 ' in blocks[0] and 'last=1 eom=1' in blocks[-1]
                assert int(next(l.split()[1] for l in lines if l.startswith('FINISH646 '))) > 0
                raw, combined, bad, ratio, clean = score(d/'eq.stream', data)
                n, v, _ = events[3*i:3*i+3]
                assert bad.sum() == int(n) and abs(float(v)-ratio) < 1e-6
                outside = np.setdiff1d(np.flatnonzero(bad), support)
                counts.extend([len(outside), clean.sum()])
                tally[int(wrong)] += [1, ratio > .98, clean.sum() >= 4]
                arrays.append((raw, combined))
                values.append(data)
            assert (values[0] == values[1]) == (gain < 0)
            assert [np.count_nonzero(a != b) for a, b in zip(*arrays)] == list(map(int, events[6:]))
            print(seed, name, *events, *counts)
    print('total, ratio flags, residual flags (exact then wrong)', tally.tolist())


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    audit(*map(Path, sys.argv[1:]))
