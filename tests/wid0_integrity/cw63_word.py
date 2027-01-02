# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc CW63 word-two check after verify. Never make a delivery."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from cw01_stock import check
from cw62_audio import encode, scores, tables
from cw63_score import subtract


def decode(binary, metrics):
    data = np.asarray(metrics)
    check(data.shape == (len(metrics), 40, 4) and np.isfinite(data).all(), 'metric shape')
    rows = [str(len(metrics))] + [str(float(x)) for x in data.ravel()]
    reply = subprocess.check_output([binary], text=True, input='\n'.join(rows), timeout=5)
    words = [int(v) for v in reply.split()]
    check(len(words) == len(metrics) and all(0 <= w < 2**40 for w in words), 'word output')
    check(words == reference(data), 'independent path disagreement')
    return words


def reference(data):
    """Cross-check C++ by tracing both predecessors for each next state in NumPy."""
    x = np.asarray(data)
    check(x.ndim == 3 and x.shape[1:] == (40, 4) and np.isfinite(x).all(), 'reference')
    a, b, c, d = np.moveaxis(x, 2, 0)
    msb = np.maximum(a, b)-np.maximum(c, d)
    lsb = np.maximum(a, c)-np.maximum(b, d)
    block = np.stack((msb, lsb), axis=2).reshape(len(x), 80)
    soft = block[:, (11*np.arange(80)) % 80].reshape(len(x), 40, 2)
    signs = np.array([[(-1)**((reg & g).bit_count()) for g in (0x6d, 0x4f)]
                      for reg in range(128)])
    branches = (soft @ signs.T).reshape(len(x), 40, 2, 64)
    parents = np.arange(128).reshape(2, 64) >> 1
    weights = np.zeros((len(x), 64))
    trace = []
    for i in range(120):
        paths = weights[:, parents] + branches[:, i % 40]
        trace.append(np.argmax(paths, axis=1))
        weights = np.max(paths, axis=1)
        weights -= weights.max(axis=1, keepdims=True)
    state = np.argmax(weights, axis=1)
    bits = np.zeros((len(x), 40), dtype=np.uint64)
    for i in range(119, 39, -1):
        if i < 80:
            bits[:, (i+6) % 40] = state & 1
        state = parents[trace[i][np.arange(len(x)), state], state]
    return [int(''.join(map(str, row)), 2) for row in bits]


def infer(x, start, first, basis, pulse):
    check(0 <= first < 2**40, 'word one')
    y, _ = subtract(x, start)
    raw_hz, raw = scores(x, start, first, basis, pulse)
    hz, corrected = scores(y, start, first, basis, pulse)
    check(hz == raw_hz, 'carrier')
    return raw, corrected


def study(root, basis_file, binary):
    basis, pulse = tables(basis_file)
    # Confirm bit ordering and sign without relying on any measured case.
    known = [0, 2**40-1, 0x123456789a] + [1 << i for i in range(40)]
    ideal = [np.eye(4)[encode(w, basis)] for w in known]
    check(decode(binary, ideal) == known, 'encoder to decoder')
    metrics, receipts, hashes = [], [], set()
    for n in (26143404, 26143405, 26143504, 26143505):
        for m in ('dual', 'dip', 'third', 'combined'):
            folder = root/f'{n}-{m}'
            _, seed, mode, _, h, rows = json.loads((folder/'row.json').read_text())
            data = (folder/'wave').read_bytes()
            check((seed, mode) == (n, m) and sha256(data).hexdigest() == h
                  and h not in hashes, 'receipt')
            hashes.add(h)
            native = rows[0][0]
            end = next(i for i, s in enumerate(native) if s.startswith(('local ', 'observer ')))
            stages = [s.split() for s in native[4:end] if s.startswith('0 ') and len(s.split()) == 7]
            check(len(stages) >= 2, 'trace')
            first, second = [int(row[-1]) for row in stages[:2]]
            start = round(float(native[2].split()[15]))
            metrics.extend(infer(np.frombuffer(data, np.float64), start, first, basis, pulse))
            receipts.append((folder.name, native, first, second))
    words = decode(binary, metrics)
    total = Counter()
    for (name, lines, first, second), a, b in zip(receipts, words[::2], words[1::2], strict=True):
        truth = bytes.fromhex(lines[1].split()[0])
        stock = lines[2].split()
        check(first.to_bytes(5, 'big') == truth[:5] and stock[10] in ('0', '1'), 'training')
        group = 'miss' if stock[10] == '0' else 'exact'
        if group == 'exact':
            check(bytes.fromhex(stock[17]) == truth, 'wrong control')
        ref = int.from_bytes(truth[5:10], 'big')
        total[group] += 1
        errors = [(w ^ ref).bit_count() for w in (second, a, b)]
        for label, e in zip(('native', 'raw', 'corrected'), errors):
            total[group, label, 'exact'] += int(e == 0)
            total[group, label, 'errors'] += e
        print(name, group, errors)
    check(total['miss'] == 2 and total['exact'] == 14, 'coverage')
    print(dict(total))
    return 0 if all(total[g, 'corrected', 'exact'] == total[g] for g in ('miss', 'exact')) else 3


if __name__ == '__main__':
    sys.exit(study(*(Path(p).resolve() for p in sys.argv[1:])))
