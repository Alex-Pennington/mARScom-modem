# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent receipt and raw-score recount for the CW64 stopping prefix only."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw45_audit import MARKER
from cw49_audit import classify
from cw60_audit import validate_cut
from cw61_audit import MODES, noise, observe
from cw62_audio import encode, tables
from cw63_score import predict
from cw63_word import reference


def read(root, n, mode):
    p = root/f'{n}-{mode}'
    key, seed, m, first, h, rows = json.loads((p/'row.json').read_text())
    data = (p/'wave').read_bytes()
    check((seed, m, first) == (n, mode, (MODES.index(mode)+n) % 2)
          and sha256(data).hexdigest() == h, 'pair')
    (a, _), (b, log) = rows
    msg = bytes.fromhex(a[1].split()[0])
    check(len(msg) == 15-n%2 and b[1].split()[0] == msg.hex(), 'message')
    return key, h, data, msg, a, b, log


def native(lines):
    stop = next(i for i, s in enumerate(lines) if s.startswith(('observer ', 'local ')))
    return [int(s.split()[-1]) for s in lines[4:stop]
            if s.startswith('0 ') and len(s.split()) == 7]


def marker(words):
    buf = 0
    for j, word in enumerate(words):
        for bit in range(40):
            buf = ((buf << 1) | ((word >> (39-bit)) & 1)) & 0xffffffff
            if 40*j+bit >= 31 and buf == 0x4b65a5b2:
                return 40*j+bit-31
    return -1


def fit(x, start, first, basis, pulse):
    y = x[start:start+5120].reshape(40, 128)[:, 32:96]
    refs = pulse[np.arange(40), encode(first, basis)]
    z = y*refs.conj()/np.linalg.norm(y, axis=1)[:, None]
    grid = range(1672, 1929, 4)
    return max(grid, key=lambda hz: np.linalg.norm(
        z @ np.exp(-2j*np.pi*hz*np.arange(32, 96)/9600)))


def project(x, start, hz, pulse):
    count = min(4, (len(x)-start)//5120)
    data = x[start:start+count*5120].reshape(count, 40, 128)[:, :, 32:96]
    templates = pulse*np.exp(2j*np.pi*hz*np.arange(32, 96)/9600)
    return np.array([[[abs(np.vdot(p, y))**2/np.dot(y, y) for p in bank]
                      for bank, y in zip(templates, blk)] for blk in data])


def audit(root, binary):
    basis, pulse = tables(binary)
    order = [(26143604+i, m) for m in MODES for i in (0, 1)][:11]
    check({p.name for p in root.iterdir()} == {f'{n}-{m}' for n, m in order}, 'stop prefix')
    totals, cost, pins, seen, messages = Counter(), Counter(), set(), set(), {}
    for n, m in order:
        key, h, data, msg, a, b, log = read(root, n, m)
        pins.add(key)
        check(h not in seen and len(pins) == 1 and messages.setdefault(n, msg) == msg, 'drift')
        seen.add(h)
        for i, lines in enumerate((a, b)):
            check(lines[0].split()[:2] == ['reads', str(i)], 'arm')
            obs, = [s.split() for s in lines if s.startswith('observer ')]
            cost['peak'] = max(cost['peak'], int(obs[2]))
        cost['native'] += int(a[1].split()[1])
        cost['cw49'] += sum(map(int, b[1].split()[1:3])) + int(log[-1].split()[1])
        cost['observer'] += int(obs[1])
        labels = [a[2], a[3]]+[x[6] if x[4].startswith('prefix ') else x[3] for x in (a, b)]
        state = ''.join(classify(line, msg, m) for line in labels)
        check(state == ('EEEE' if m in ('clean', 'other', 'dual') else 'MMMM'), 'outputs')
        totals[m, state] += 1
        if m.startswith('null'):
            totals.update(noise(a))
            totals['native_id'] += int(labels[0].split()[4])
            totals['attempt'] += int(labels[0].split()[9])
            continue
        if m == 'other':
            continue
        if m == 'cut':
            validate_cut(root, n, m, data)
        if m == 'dual':
            obs, _ = observe(a[:-1], msg, state)
            check(not obs['flag'] and not obs['exact_competing'], 'alternative')
        x = np.frombuffer(data, np.float64)
        v = native(a)
        check(v and v == native(b), 'native words')
        start = round(float(a[2].split()[15]))
        check(not any(predict(x[start+5120:start+10240], k)[0] for k in (0, 1)), 'bypass')
        hz = fit(x, start, v[0], basis, pulse)
        metrics = project(x, start, hz, pulse)
        w = reference(metrics)
        pos = marker(w)
        target = words(msg)
        errors = [(u ^ t).bit_count() for u, t in zip(w, target)]
        print(n, m, 'start, Hz, end, errors', start, hz, pos, errors)
        if m == 'clean':
            check(w == target and pos == len(msg)*8, 'clean')
        elif m == 'cut':
            check(len(w) == 3 and pos < 0, 'cut')
        else:
            check(len(w) == 4 and v == target and marker(v) == 120
                  and errors[1] == 0 and pos < 0, 'stopping comparison')
            print('native end', marker(v), 'marker errors', (w[3] >> 8 ^ 0x4b65a5b2).bit_count())
    check(messages[26143604][:14] == messages[26143605], 'prefix')
    print('totals', dict(totals))
    print('CPU ns and peak KiB', dict(cost))


def words(msg):
    buf = (msg+MARKER).ljust(20, b'\0')
    return [int.from_bytes(buf[i:i+5], 'big') for i in range(0, 20, 5)]


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve())
