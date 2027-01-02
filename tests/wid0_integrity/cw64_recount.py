# SPDX-License-Identifier: GPL-3.0-or-later
"""Recount the 13 saved CW64 transfer pairs, including the rejected observation."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, noise
from cw63_score import predict
from cw63_word import reference
from cw64_audit import native, words, marker, tables, fit, project


def independent_tail(x, start, hz, pulse):
    """Score one word by direct projections and train only on the other group."""
    ref = pulse*np.exp(2j*np.pi*hz*np.arange(32, 96)/9600)
    trials = {}
    for d in range(-24, 25):
        win = x[start+32+d:start+5120-32+d]
        y = np.lib.stride_tricks.sliding_window_view(win, 64)[::128]
        check(y.shape == (40, 64), 'window')
        trials[d] = abs((ref.conj() @ y[:, :, None])[:, :, 0])**2/np.sum(y*y, axis=1)[:, None]
    out = np.empty((40, 4))
    offsets = []
    for k in (0, 1):
        best = max(trials, key=lambda d: (trials[d][1-k::2].max(axis=1).sum(), -abs(d), -d))
        out[k::2] = trials[best][k::2]
        offsets.append(best)
    return out, offsets


def recount(root, binary):
    order = [(26143804+i, m) for m in MODES for i in (0, 1)][:13]
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in order}, 'prefix')
    basis, pulse = tables(binary)
    pins, seen, messages, total, cpu = set(), set(), {}, Counter(), Counter()
    for n, m in order:
        p = root/f'{n}-{m}'
        tag, seed, label, first, h, rows = json.loads((p/'row.json').read_text())
        wave = (p/'wave').read_bytes()
        pins.add(tag)
        check((seed, label, first) == (n, m, (n+MODES.index(m)+1) % 2)
              and sha256(wave).hexdigest() == h and h not in seen and len(pins) == 1, 'pair')
        seen.add(h)
        (a, _), (b, logs) = rows
        msg = bytes.fromhex(a[1].split()[0])
        check(len(msg) == 15-n%2 and messages.setdefault(n, msg) == msg
              and msg.hex() == b[1].split()[0], 'truth')
        for j, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(j)], 'arm')
            obs, = [s.split() for s in lines if s.startswith('observer ')]
            cpu['peak'] = max(cpu['peak'], int(obs[2]))
        cpu['native'] += int(a[1].split()[1])
        cpu['cw49'] += sum(map(int, b[1].split()[1:3])) + int(logs[-1].split()[1])
        cpu['observer'] += int(obs[1])
        labels = [a[2], a[3]]+[v[6] if v[4].startswith('prefix ') else v[3] for v in (a, b)]
        state = ''.join(classify(z, msg, m) for z in labels)
        check(state == ('MMMM' if m in ('cut', 'null', 'nullcw') else 'EEEE'), 'outcomes')
        total[m, state] += 1
        if m.startswith('null'):
            total.update(noise(a))
            total['id'] += int(a[2].split()[4])
            total['attempt'] += int(a[2].split()[9])
            continue
        if m == 'other':
            continue
        validate_cut(root, n, m, wave)
        x = np.frombuffer(wave, np.float64)
        v = native(a)
        start = round(float(a[2].split()[15]))
        check(v and v == native(b) and not any(predict(x[start+5120:start+10240], k)[0]
                                               for k in (0, 1)), 'native or sweep')
        hz = fit(x, start, v[0], basis, pulse)
        metrics = project(x, start, hz, pulse)
        fixed = reference(metrics)
        shifts = []
        for j in range(2, len(metrics)):
            metrics[j], choice = independent_tail(x, start+5120*j, hz, pulse)
            shifts.append(choice)
        trial = reference(metrics)
        expected = words(msg)[:3 if m == 'cut' else 4]
        errors = [(u ^ w).bit_count() for u, w in zip(trial, expected)]
        check(len(trial) == len(expected) and trial == fixed and
              errors == ([0, 16, 0, 0] if m == 'dip' else [0]*len(expected)), 'errors')
        check(marker(trial) == (-1 if m == 'cut' else 8*len(msg)), 'end')
        if m != 'cut':
            check(v == expected, 'native mismatch')
        print(n, m, hz, shifts, 'errors', errors, 'end', marker(trial))
    check(messages[26143804][:14] == messages[26143805], 'length partners')
    print(dict(total))
    print('CPU ns and peak KiB', dict(cpu))


if __name__ == '__main__':
    recount(Path(sys.argv[1]), Path(sys.argv[2]).resolve())
