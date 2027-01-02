# SPDX-License-Identifier: GPL-3.0-or-later
"""CW64 post-stop word metric comparison. No message construction or receiver calls."""
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

from cw01_stock import check
from cw62_audio import encode, margins, tables
from cw63_word import reference
from cw64_audit import fit, native, project


def soft(scores):
    check(scores.shape == (40, 4) and np.isfinite(scores).all(), 'scores')
    a, b, c, d = scores.T
    return np.column_stack((np.maximum(a, b)-np.maximum(c, d),
                            np.maximum(a, c)-np.maximum(b, d)))


def objective(values, labels):
    bits = np.column_stack((labels >> 1, labels & 1)).astype(int)
    return float(np.sum((1-2*bits)*values))


def closed(values):
    """WID 0 short, K=7 convolutional code. One survivor per start and end state."""
    obs = values.ravel()[(11*np.arange(80)) % 80].reshape(40, 2)
    outputs = np.array([[(-1)**((reg & g).bit_count()) for g in (0x6d, 0x4f)]
                        for reg in range(128)])
    metric = np.full((64, 64), -np.inf)
    np.fill_diagonal(metric, 0.)
    trace = []
    for pair in obs:
        branch = (outputs @ pair).reshape(2, 64)
        options = np.repeat(metric.reshape(64, 2, 32), 2, axis=2)+branch
        trace.append(np.argmax(options, axis=1))
        metric = options.max(axis=1)
    start = int(np.argmax(np.diag(metric)))
    state = start
    bits = [0]*40
    for i in range(39, -1, -1):
        bits[(i+6) % 40] = state & 1
        state = (state >> 1)+32*int(trace[i][start, state])
    check(start == state, 'open traceback')
    return int(''.join(map(str, bits)), 2), float(metric[start, start])


def audit(root, binary):
    basis, pulse = tables(binary)
    for w in [0, 2**40-1, 0x123456789a]+[1 << k for k in range(40)]:
        check(closed(soft(np.eye(4)[encode(w, basis)])) == (w, 80.), 'ideal codeword')
    passed = 0
    for n, m in [(26143804, 'clean'), (26143805, 'clean'), (26143804, 'dual'),
                 (26143805, 'dual'), (26143804, 'dip')]:
        path = root/f'{n}-{m}'
        _, seed, mode, _, h, rows = json.loads((path/'row.json').read_text())
        data = (path/'wave').read_bytes()
        check((seed, mode) == (n, m) and sha256(data).hexdigest() == h, 'pair')
        lines = rows[0][0]
        x = np.frombuffer(data, np.float64)
        start = round(float(lines[2].split()[15]))
        first, second = native(lines)[:2]
        hz = fit(x, start, first, basis, pulse)
        scores = project(x, start, hz, pulse)[1]
        values = soft(scores)
        best, optimum = closed(values)
        wrap, = reference([scores])
        a, b, c = [encode(w, basis) for w in (second, wrap, best)]
        base, trial, recomputed = [objective(values, v) for v in (a, b, c)]
        check(abs(optimum-recomputed) < 1e-12 and optimum+1e-12 >= max(base, trial), 'metric')
        truth = int.from_bytes(bytes.fromhex(lines[1].split()[0])[5:10], 'big')
        check(second == truth, 'native reference')
        errors = ((wrap ^ truth).bit_count(), (best ^ truth).bit_count())
        check(errors[0] == (16 if m == 'dip' else 0), 'wrap')
        print(n, m, 'errors', errors, 'same', best == wrap, 'soft vs native',
              (trial-base, optimum-base), 'joint wrap vs native', margins(scores, a, b),
              'joint closed vs native', margins(scores, a, c))
        passed += int(best == truth)
    print('closed exact', passed, 'of 5')
    return 0 if passed == 5 else 3


if __name__ == '__main__':
    sys.exit(audit(Path(sys.argv[1]), Path(sys.argv[2]).resolve()))
