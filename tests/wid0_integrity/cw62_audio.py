# SPDX-License-Identifier: GPL-3.0-or-later
"""CW62 archived audio challenge after verify. No receiver replay or new deliveries."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from cw01_stock import check
from cw61_audit import MODES


def tables(binary):
    data = subprocess.check_output([binary], timeout=5)
    check(len(data) == 165440, 'basis size')
    basis = np.frombuffer(data, np.uint8, 1600).reshape(40, 40)
    pulse = np.frombuffer(data, np.complex128, offset=1600).reshape(40, 4, 64)
    # A single input bit affects ten different symbols, one coded bit per symbol.
    check(set(np.unique(basis)) == {0, 1, 2} and np.all((basis != 0).sum(axis=1) == 10)
          and np.all(np.bitwise_or.reduce(basis, axis=0) == 3), 'basis values')
    check(np.isfinite(pulse).all() and np.linalg.norm(pulse, axis=2).min() > 0, 'pulses')
    return basis, pulse / np.linalg.norm(pulse, axis=2, keepdims=True)


def encode(word, basis):
    check(0 <= word < 2**40, 'packed word')
    return np.bitwise_xor.reduce(basis[[bool((word >> k) & 1) for k in range(40)]], axis=0)


def scores(x, start, first, basis, pulse):
    """No reference bits, channel settings or second-word choices enter the fit."""
    y = x[start:start+10240].reshape(2, 40, 128)[:, :, 32:96]
    energy = np.linalg.norm(y, axis=2, keepdims=True)
    check(start >= 0 and np.isfinite(energy).all() and energy.min() > 0, 'energy')
    u, v = y / energy
    hz = np.arange(1672, 1929, 4)
    mix = np.exp(-2j*np.pi*hz[:, None]*np.arange(32, 96)/9600)
    template = pulse[np.arange(40), encode(first, basis)]
    train = np.einsum('jk,jk,hk->hj', u, template.conj(), mix)
    j = int(np.argmax(np.sum(abs(train)**2, axis=1)))
    test = np.einsum('jk,jdk,k->jd', v, pulse.conj(), mix[j])
    return int(hz[j]), abs(test)**2


def margins(s, a, b):
    """Positive differences favor b. Abstain on an empty group."""
    delta = s[np.arange(40), b] - s[np.arange(40), a]
    parts = [delta[(a != b) & (np.arange(40) % 2 == k)] for k in (0, 1)]
    return tuple(float(d.mean()) if d.size else 0. for d in parts)


def rank(lines, x, basis, pulse):
    stock = lines[2].split()
    payload = bytes.fromhex(stock[17])
    check(stock[8:11] == ['17', '1', '1'] and len(payload) >= 10, 'stock')
    first = int.from_bytes(payload[:5], 'big')
    final = int.from_bytes(payload[5:10], 'big')
    hz, s = scores(x, round(float(stock[15])), first, basis, pulse)
    stages = tuple(map(int, lines[-1].split()[-3:]))
    check(lines[-1].startswith('recovery62 ') and stages[2] == final, 'native')
    choices = {'first': stages[0], 'rescore': stages[1]}
    pos, = [i for i, row in enumerate(lines) if row.startswith('observer ')]
    views = [r.split() for r in lines[pos+1:pos+3]]
    if all(r[10] == '1' for r in views) and views[0][17] == views[1][17]:
        other = bytes.fromhex(views[0][17])
        check(len(other) == len(payload) and other[:5]+other[10:] == payload[:5]+payload[10:],
              'outside word')
        choices['local'] = int.from_bytes(other[5:10], 'big')
    native = encode(final, basis)
    actual = {k: (w, margins(s, native, encode(w, basis)))
              for k, w in choices.items() if w != final}
    flips = [margins(s, native, native ^ col) for col in basis]
    return payload, stages, hz, actual, flips


def audit(root, binary):
    basis, pulse = tables(binary)
    roster = [(n+i, m) for n in (26143204, 26143304) for m in MODES for i in (0, 1)][:-1]
    check({f'{n}-{m}' for n, m in roster} == {p.name for p in root.iterdir()}, 'stop prefix')
    t = Counter()
    for n, mode in roster:
        if mode not in ('dual', 'dip', 'third', 'combined'):
            continue
        path = root/f'{n}-{mode}'
        _, seed, m, _, h, rows = json.loads((path/'row.json').read_text())
        wave = (path/'wave').read_bytes()
        check((n, mode) == (seed, m) and sha256(wave).hexdigest() == h, 'saved pair')
        x = np.frombuffer(wave, np.float64)
        a, b = [rank(lines, x, basis, pulse) for lines, _ in rows]
        check(a == b, 'guard changed scores')
        payload, stages, hz, actual, flips = a
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        ref = int.from_bytes(msg[5:10], 'big')
        exact = payload == msg
        t['exact' if exact else 'wrong'] += 1
        if exact:
            t['flips'] += len(flips)
            bad = sum(min(d) > 1e-12 for d in flips)
            t['false_flip'] += bad
            t['affected'] += int(bad > 0)
            t['native_wins'] += sum(max(d) < -1e-12 for d in flips)
            print(n, mode, hz, 'false flips', bad)
        else:
            u, v, w = [k ^ ref for k in stages]
            print(n, mode, hz, 'all wrong', (u & v & w).bit_count(),
                  'majority wrong', ((u & v) | (u & w) | (v & w)).bit_count())
        for label, (word, d) in actual.items():
            prefer = min(d) > 1e-12
            print(n, mode, label, 'errors', (word ^ ref).bit_count(), 'margins', d)
            t['false_actual'] += int(exact and prefer)
            t['confirmed'] += int(not exact and label == 'local' and word == ref and prefer)
    check((t['exact'], t['wrong'], t['flips']) == (14, 1, 560), 'coverage')
    print(dict(t))
    return 0 if t['confirmed'] == 1 and not (t['false_actual'] or t['false_flip']) else 3


if __name__ == '__main__':
    sys.exit(audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
