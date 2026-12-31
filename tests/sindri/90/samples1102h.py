# SPDX-License-Identifier: GPL-3.0-or-later
"""Fixed timing at clean complex baseband. No demodulator or decoder success implied."""
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import upfirdn

import width1102g as w
from scope1102b import load, require


def encode(probe, payload):
    request = ' '.join(map(str, [len(payload), *payload])).encode()
    raw = subprocess.check_output([probe], input=request)
    z = np.frombuffer(raw, dtype=np.complex64).astype(complex)
    require(z.size == (len(payload)//45+1)*1440 and np.allclose(abs(z), 1, atol=0.0002, rtol=0), 'bad symbol stream')
    return z


def sample(rc, z, plain):
    n = np.arange(z.size)
    probes = n % 40 >= 20
    reference = rc.PSK8[rc.SCR[n % 160]]
    different = probes & (abs(z-reference) > 0.1)
    require(np.all((n[different]//40) % 36 >= 34) and different.any(), 'probe mismatch')
    if plain:
        z = np.where(different, -z, z)
        require(np.allclose(z[probes], reference[probes], atol=0.0002), "unexpected probe phase")
    h = rc.rrc()
    pulse = np.convolve(h, h[::-1])
    center = len(h)-1
    x = upfirdn(pulse/pulse[center], z, up=rc.SPS)
    return x[center:center+len(z)*rc.SPS]


def windows(rc, obs, width, lines):
    pok, dok, dp, dd, sep = obs
    nf = len(pok)
    require(36 >= width >= 34 and (width == 36 or width == nf//lines), 'wrong partition')
    passed = []
    for i in range(lines):
        start = i*width
        length = min(nf-start, width)
        require(length > 2, 'no support')
        with redirect_stdout(StringIO()) as out:
            rc.print_window_check(i, start, length, pok, dok, dp, dd, 20, 20, sep, '600')
        word = out.getvalue().split('; verdict ')[-1].strip().split(':')[0]
        require(word in ('real', 'NOT REAL', 'NOT VERIFIABLE'), 'unknown verdict')
        sl = slice(start, start+length-2)
        ti = rc.TAUS.index(rc.TAU)
        passed.append((word, int(dp[sl, ti].sum()), int(dd[sl, ti].sum())))
    return passed


def trial(rc, probe, lines, bias, plain):
    original = bytes((101*i+bias) % 256 for i in range(45*lines))
    clean = encode(probe, original)
    received = sample(rc, clean, plain)
    for name, bits in w.CASES.items():
        claimed = bytearray(original)
        for bit in bits:
            byte, shift = divmod((lines-2)*360+bit, 8)
            claimed[byte] ^= 1 << shift
        ref = encode(probe, claimed) if bits else clean
        changed = np.flatnonzero(abs(clean-ref) > 0.1)
        require(np.all(changed % 40 < 20) and bool(changed.size) == bool(bits), 'wrong changes')
        expected = sample(rc, ref, plain) if bits else received
        for nf in (35*lines-1, 35*lines):
            off = np.zeros(nf, dtype=int)
            # Physical width in the equalizer, printed width in the verdict loop.
            obs = rc.frame_agreement(received, 0, expected, 0, '600', nf, off, soft=True, fpb=36)
            for width in (nf//lines, 36):
                values = windows(rc, obs, width, lines)
                yield (lines, plain, name, nf, width), values


def expected(name, width, plain):
    """Expected far data counts in the last two windows."""
    return {
        'exact': {34: (0, 0), 35: (0, 0), 36: (0, 0)},
        'split': {34: (0, 2), 35: (1, 1), 36: (2, 0)},
        'first': {34: (0, 2), 35: (1, 3+plain), 36: (2, 2+plain)},
        'next': {34: (0, 0), 35: (0, 2+plain), 36: (0, 2+plain)}
    }[name][width]


def verify(records):
    missing = {(lines, plain, name, nf, width)
               for lines in w.LENGTHS for plain in (False, True) for name in w.CASES
               for nf in (35*lines-1, 35*lines) for width in (nf//lines, 36)}
    counts = Counter()
    for key, rows in records:
        require(key in missing, 'duplicate or unexpected trial')
        missing.remove(key)
        lines, plain, name, nf, width = key
        want = (0,)*(lines-2)+expected(name, width, plain)
        require(len(rows) == lines, 'incomplete observation')
        for (verdict, probes, data), n in zip(rows, want, strict=True):
            require(probes == 0 and data == n, 'far counts changed')
            require(verdict == ('real' if n < 2 else 'NOT REAL'), 'different verdict')
        passed = all(row[0] == 'real' for row in rows)
        counts[plain, width == 36, 'exact' if name == 'exact' else ('accepted' if passed else 'rejected')] += 1
    require(not missing, 'incomplete pairs')
    return counts


def audit(rc, probe, bias=87):
    return verify(record for n in w.LENGTHS for plain in (False, True)
                  for record in trial(rc, probe, n, bias, plain))


if __name__ == '__main__':
    _, checker = load(Path(sys.argv[1]))
    print(audit(checker, str(Path(sys.argv[2]).resolve())))
