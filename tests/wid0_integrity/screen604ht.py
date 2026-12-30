# SPDX-License-Identifier: GPL-3.0-or-later
"""Reproduce the WID 0 Short preliminary joint scoring comparison."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from controls604ht import SELECTED, CASES
from kit604ht import build


def parse(text):
    ref, a, b = text.splitlines()
    truth = bytes.fromhex(ref)
    if not truth or truth.hex() != ref.lower():
        raise ValueError("invalid reference")
    arms = []
    for i, line in enumerate((a, b)):
        f = line.split()
        if len(f) not in (9, 10) or int(f[0]) != i:
            raise ValueError("invalid pair")
        state = list(map(int, f[1:6]))
        acq, ident, eom, end, blocks = state
        cost = list(map(int, f[6:9]))
        data = bytes.fromhex(''.join(f[9:]))
        if not 0 <= eom <= ident <= acq <= 1 or blocks < 0 or min(cost) <= 0:
            raise ValueError("invalid state or cost")
        if (eom and (end < 0 or (end+7)//8 != len(data))) or (not eom and end != -1):
            raise ValueError("invalid endpoint")
        errors = None
        if eom and end == 8*len(truth):
            errors = sum((x ^ y).bit_count() for x, y in zip(truth, data))
        arms.append((state, data, errors, cost))
    return arms


def assess(pair, mode):
    (x, a, m, _), (y, b, n, _) = pair
    if x != y:
        raise ValueError("endpoint or state changed")
    if mode == 'null' and (x[2] or a or b):
        raise ValueError("noise delivery")
    if mode == 'single' and (m != 0 or n != 0):
        raise ValueError("clean control failed")
    if x[2] and (m is None or n is None or n > m):
        raise ValueError("bad endpoint or extra bit errors")
    if not x[2] and a != b:
        raise ValueError("fragment changed")
    return m, n


def summarize(records):
    expected = [(19, 0), (45, 23), (6, 0), (0, 0), (17, 17), (0, 0),
                (None, None), (None, None), (None, None), (10, 0), (0, 0),
                (0, 0), (None, None), (None, None), (0, 0)]
    panel = SELECTED + CASES
    if set(records) != {c[0] for c in panel}:
        raise ValueError("incomplete panel")
    for start, stop in [(0, 6), (6, 15)]:
        totals = [[0, 0, 0, 0] for _ in range(2)]
        for j in range(start, stop):
            case = panel[j]
            out, trace = records[case[0]]
            arms = parse(out)
            errors = assess(arms, case[-2])
            if errors != expected[j]:
                raise ValueError((case[0], errors))
            for t, (_, _, err, (cpu, wall, rss)) in zip(totals, arms):
                t[0] += int(err == 0)
                t[1] += cpu
                t[2] += wall
                t[3] = max(t[3], rss)
            print(case[0], arms[0][0], errors, trace.strip())
        print("exact, CPU ns, elapsed ns, peak KiB", totals)


def main():
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        exe = d/'pair'
        build(exe)
        records = {}
        for seed, *args, order in SELECTED + CASES:
            cmd = [exe, seed, 'short', *args, 'both', order, d/'wave']
            p = subprocess.run(list(map(str, cmd)), capture_output=True,
                               text=True, check=True, timeout=220)
            records[seed] = p.stdout, p.stderr
        summarize(records)


if __name__ == '__main__':
    main()
