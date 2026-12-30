# SPDX-License-Identifier: GPL-3.0-or-later
"""Frozen paired screen for the first-pass agreement guard. Standard library."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

# seed, dB, Hz, ppm, ms, relative dB, low, high, mode, order
CASES = [
    (4802604, -5, 75, 20, .5, 6, 300, 2700, 'dual', 1),
    (4802604, 8, 75, 20, .5, 6, 300, 2700, 'dual', 1),
    (4908437, -5, -75, -20, .5, 6, 300, 2700, 'dual', 2),
    (29126423, -3, -75, -20, 1, 0, 300, 2700, 'dual', 2),
    (29126423, 8, -75, -20, 1, 0, 300, 2700, 'dual', 2),
    (4809789, -3, -75, -20, .5, 6, 450, 2550, 'dual', 1),
    (4808973, -3, -75, -20, .5, 0, 450, 2550, 'dual', 1),
    (4904431, -3, -75, -20, .5, -6, 450, 2550, 'dual', 2),
    (4907361, -3, -75, -20, .5, 6, 300, 2350, 'dual', 2),
    (33126401, -5, 75, 20, .5, 6, 300, 2700, 'null', 1),
    (33126402, -3, -75, -20, 1, 0, 450, 2550, 'null', 2),
    (33126403, 35, 0, 0, 0, 0, 300, 2700, 'single', 1),
]


def pair(exe, case, wave):
    seed, *cfg = case
    truth, *lines = subprocess.check_output(
        list(map(str, [exe, seed, 'short', *cfg[:-1], 'both', cfg[-1], wave])),
        text=True, timeout=90).splitlines()
    if len(lines) != 2 or not bytes.fromhex(truth):
        raise ValueError('missing pair')
    arms, costs = [], []
    for i, line in enumerate(lines):
        fields = line.split()
        if len(fields) not in (9, 10) or fields[0] != str(i):
            raise ValueError('invalid arm')
        arms.append([*map(int, fields[1:6]), *fields[9:]] if len(fields) == 10
                    else [*map(int, fields[1:6]), ''])
        costs.append(list(map(int, fields[6:9])))
    return truth, arms, costs


def errors(t, a):
    if a[:4] != [1, 1, 1, len(t)*4] or len(a[5]) != len(t):
        return None
    return (int(t, 16) ^ int(a[5], 16)).bit_count()


def check(i, truth, arms):
    a, b = arms
    if i == 1:
        return a[2:5] == [0, -1, 11] and errors(truth, b) == 0
    if CASES[i][8] == 'null':
        return a == b and not a[2] and not a[5]
    if i == 3:
        return a == b and a[2:] == [0, -1, 1, truth[:10]]
    return a == b and errors(truth, a) == {0: 19, 2: 21, 5: 22, 7: 19}.get(i, 0)


if __name__ == '__main__':
    exe = Path(sys.argv[1]).resolve()
    failures = []
    with TemporaryDirectory() as tmp:
        for i, case in enumerate(CASES):
            t, arms, costs = pair(exe, case, Path(tmp)/'audio')
            if not check(i, t, arms):
                failures.append(i)
            print(i, case[:2], [a[:5]+[errors(t, a)] for a in arms],
                  arms[0] != arms[1], costs, flush=True)
    if failures:
        sys.exit(f'failed {failures}')
