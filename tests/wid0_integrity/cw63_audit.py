# SPDX-License-Identifier: GPL-3.0-or-later
"""CW63 post hoc audit. Run after frozen verify, never call the receiver."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, observe, noise
from cw62_audit import stage
from cw62_audio import rank, tables
from cw63_score import predict


def compare(y, word, hz, basis, pulse, masks):
    """Re-encode with binary matrix multiplication, compare with direct inner products."""
    bits = (np.uint64(word) >> np.arange(40, dtype=np.uint64)) & 1
    words = np.vstack((bits, np.bitwise_xor(bits, masks))).astype(int)
    labels = (words @ (basis & 1)) % 2 + 2*((words @ (basis >> 1)) % 2)
    osc = np.exp(2j*np.pi*hz*np.arange(32, 96)/9600)
    energy = np.array([[abs(np.vdot(p*osc, w))**2 / np.dot(w, w)
                        for p in bank] for w, bank in zip(y, pulse)])
    z = energy[np.arange(40), labels]
    difference = z[1:]-z[0]
    changed = labels[1:] != labels[0]
    parts = []
    for j in (0, 1):
        count = changed[:, j::2].sum(axis=1)
        parts.append(difference[:, j::2].sum(axis=1)/np.maximum(1, count))
    return np.array(parts).T


def measurements(x, partner, start):
    """Compare to paired signal and analytic phase at every held-out sample."""
    offset = start+5120
    y = x.copy()
    word = x[offset:offset+5120]
    errors = []
    for j in (0, 1):
        index = np.array([128*k+i for k in range(j, 40, 2) for i in range(32, 96)])
        active, (hz, slope, _), a, wave = predict(word, j)
        check(active == (partner is not None), 'activation')
        if not active:
            continue
        i = offset+index
        y[i] -= wave
        # Recover phase origin from the predicted sinusoid. Do not use
        # the null input, the fitted phase-error method or a reference fit.
        c, s = np.linalg.solve(a.T@a, a.T@wave)
        t = (index-2560)/9600
        predicted = 2*np.pi*(hz*t + .5*slope*t*t) - np.arctan2(s, c)
        actual = 2.92 + 2*np.pi*(1638.+120.*i/31231.)*i/9600.
        residual = np.angle(np.exp(1j*(predicted-actual)))
        rms = float(np.degrees(np.mean(residual**2)**.5))
        ratio = float(np.linalg.norm(y[i]-partner[i])/np.linalg.norm(x[i]-partner[i]))
        check(rms <= 30 and ratio <= .5, 'held out prediction')
        errors.append((rms, ratio))
    return y, errors


def audit(root, binary):
    unit = np.eye(40, dtype=np.uint8)
    masks = np.vstack([unit] + [a ^ b for a, b in combinations(unit, 2)])
    check(len(set(map(bytes, masks))) == 820, 'duplicate mask')
    basis, pulse = tables(binary)
    counts, scores, seen, pins, errors = Counter(), Counter(), set(), set(), []
    messages = {}
    check(len(list(root.iterdir())) == 40, 'archive size')
    for draw, base in enumerate((26143404, 26143504)):
        for k, m in enumerate(MODES):
            for odd in (0, 1):
                n = base+odd
                folder = root/f'{n}-{m}'
                key, seed, mode, order, h, rows = json.loads((folder/'row.json').read_text())
                data = (folder/'wave').read_bytes()
                pins.add(key)
                check((seed, mode, order) == (n, m, (draw+k+odd) % 2) and len(pins) == 1
                      and h not in seen and sha256(data).hexdigest() == h, 'identity')
                seen.add(h)
                (a, _), (b, _) = rows
                msg = bytes.fromhex(a[1].split()[0])
                check(len(msg) == 15-odd and msg.hex() == b[1].split()[0]
                      and messages.setdefault(n, msg) == msg, 'truth')
                labels = [a[2], a[3]] + [v[6] if v[4].startswith('prefix ') else v[3]
                                          for v in (a, b)]
                state = ''.join(classify(v, msg, m) for v in labels)
                if m in ('clean', 'other', 'cut', 'partial', 'null', 'nullcw'):
                    check(state == ('EEEE' if m in ('clean', 'other') else 'MMMM'), 'control')
                    counts[m] += 1
                    validate_cut(root, n, m, data)
                    if m.startswith('null'):
                        counts.update(noise(a))
                        counts['id'] += int(a[2].split()[4])
                        counts['attempt'] += int(a[2].split()[9])
                    continue
                check(state in ('EEEE', 'MMMM'), 'changed delivery')
                counts[m+'_'+state] += 1
                obs, detail = observe(a[:-1], msg, state)
                check((obs, detail) == observe(b[:-1], msg, state) and not obs['flag'], 'views')
                counts.update(obs)
                record = stage(a, msg)
                check(record == stage(b, msg), 'native trace')
                if record:
                    counts['calls'] += int(bool(record[2]))
                    counts['changed'] += int(record[3][1] != record[3][2])
                x = np.frombuffer(data, np.float64)
                start = round(float(a[2].split()[15]))
                partner = {'combined': 'dip', 'third': 'dual'}.get(m)
                ref = np.fromfile(root/f'{n}-{partner}'/'wave') if partner else None
                y, e = measurements(x, ref, start)
                errors.extend(e)
                if state == 'MMMM':
                    continue
                for tag, wave in [('raw', x), ('corrected', y)]:
                    payload, _, hz, actual, flips = rank(a, wave, basis, pulse)
                    check(payload == msg and not actual, 'new alternative')
                    word = int.from_bytes(msg[5:10], 'big')
                    z = wave[start+5120:start+10240].reshape(40, 128)[:, 32:96]
                    d = compare(z, word, hz, basis, pulse, masks)
                    check(np.max(abs(d[:40]-flips)) < 1e-13 and np.isfinite(d).all(), 'margins')
                    for size, selection in [(1, d[:40]), (2, d[40:])]:
                        bad = np.flatnonzero(selection.min(axis=1) > 1.e-12)
                        wins = int(np.sum(selection.max(axis=1) < -1.e-12))
                        scores[tag, size, 'bad'] += len(bad)
                        scores[tag, size, 'wins'] += wins
                        scores[tag, size, 'split'] += len(selection)-len(bad)-wins
                        if len(bad):
                            print(n, m, tag, size, len(bad), 'first bits LSB0',
                                  np.flatnonzero(masks[int(bad[0])+(40 if size == 2 else 0)]))
        check(messages[base][:14] == messages[base+1], 'length partners')
    check(len(set(v[:14] for v in messages.values())) == 2 and len(errors) == 16, 'draws')
    print('paired checks', dict(counts))
    print('max phase degrees and residual', np.max(errors, axis=0))
    print('constructed comparisons', dict(scores))
    return 3 if any(v for (tag, _, field), v in scores.items()
                    if tag == 'corrected' and field == 'bad') else 0


if __name__ == '__main__':
    sys.exit(audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
