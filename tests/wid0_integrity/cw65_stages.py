# SPDX-License-Identifier: GPL-3.0-or-later
"""CW65 saved alternatives. Run after verify and recount. Never call the receiver."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw61_audit import MODES
from cw62 import recovery
from cw62_audio import encode, margins, scores, tables
from cw63_audit import compare
from cw63_score import subtract
from cw64_audit import fit
from cw65 import vote

MODES65 = ('combined', 'dual', 'dip', 'third')


def read(root, n, mode, pins, seen):
    p = root/f'{n}-{mode}'
    tag, seed, m, order, h, rows = json.loads((p/'row.json').read_text())
    wave = (p/'wave').read_bytes()
    pins.add(tag)
    check((seed, m, order) == (n, mode, (n+MODES.index(m)+int(n >= 26144004)) % 2)
          and sha256(wave).hexdigest() == h and h not in seen and len(pins) == 1, 'receipt')
    seen.add(h)
    (a, _), (b, _) = rows
    check(a[2] == b[2] and recovery(a) == recovery(b), 'paired native drift')
    fields = a[2].split()
    payload = bytes.fromhex(fields[17])
    check(fields[4:11] == '1 0 1 7 17 1 1'.split() and len(payload) >= 10
          and int(fields[11]) == len(payload)*8 and fields[12] == '4', 'native frame')
    words = recovery(a)[-1]
    check(words[2] == int.from_bytes(payload[5:10], 'big'), 'final copy')
    check(a[1].split()[0] == b[1].split()[0], 'reference drift')
    return np.frombuffer(wave, np.float64), round(float(fields[15])), payload, words, a[1].split()[0]


def alternatives(words):
    first, rescore, final = words
    return list(dict.fromkeys(u for u in (first, rescore) if u != final))


def contrast(x, start, payload, earlier, basis, pulse):
    """Rank observed alternatives only. Cross-check by direct projection and bit parity."""
    first = int.from_bytes(payload[:5], 'big')
    final = int.from_bytes(payload[5:10], 'big')
    masks = np.array([[(final ^ v) >> i & 1 for i in range(40)] for v in earlier], dtype=np.uint64)
    corrected, info = subtract(x, start)
    hz = fit(x, start, first, basis, pulse)
    ranks = []
    for y in (x, corrected):
        carrier, energy = scores(y, start, first, basis, pulse)
        check(hz == carrier, 'carrier')
        d = [margins(energy, encode(final, basis), encode(v, basis)) for v in earlier]
        samples = y[start+5120:start+10240].reshape(40, 128)[:, 32:96]
        direct = compare(samples, final, hz, basis, pulse, masks)
        check(np.allclose(d, direct, atol=1e-12, rtol=0)
              and list(map(vote, d)) == list(map(vote, direct)), 'margin drift')
        ranks.append(d)
    return ranks, sum(int(z[0]) for z in info)


def tally(delta):
    return {-1: 'final', 0: 'split', 1: 'earlier'}[vote(delta)]


def run(root, binary):
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for m in MODES
          for n in (26143904, 26143905, 26144004, 26144005)}, 'archive')
    basis, pulse = tables(binary)
    counts, seen, pins = Counter(), set(), set()
    for n in (26143904, 26143905, 26144004, 26144005):
        reference = None
        for mode in MODES65:
            x, start, payload, words, truth = read(root, n, mode, pins, seen)
            if reference is None:
                earlier = alternatives(words)
                check(earlier, 'missing alternatives')
                reference = payload, truth
            else:
                check(reference == (payload, truth) and not alternatives(words), 'control mismatch')
            (raw, adjusted), active = contrast(x, start, payload, earlier, basis, pulse)
            check(active == (2 if mode in ('combined', 'third') else 0), 'fold activation')
            check(payload.hex() == truth and len(payload) == 15-n%2, 'final not exact')
            group = 'observed' if mode == 'combined' else 'control'
            for j, pair in enumerate(zip(raw, adjusted)):
                for tag, delta in zip(('raw', 'adjusted'), pair):
                    counts[group, tag, tally(delta)] += 1
                print(n, mode, j, *(tuple(round(float(v), 9) for v in d) for d in pair))
    print(dict(counts))
    check(len(seen) == 16 and sum(counts.values()) == 48, 'coverage')
    return 0 if (counts['observed', 'adjusted', 'final'] == 6
                 and counts['control', 'adjusted', 'final'] == 18) else 3


if __name__ == '__main__':
    sys.exit(run(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
