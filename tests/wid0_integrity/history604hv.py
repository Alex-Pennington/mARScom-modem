# SPDX-License-Identifier: GPL-3.0-or-later
"""Eight historical veto pairs outside the joint scoring Pi primary."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from screen604ht import parse, build

# Task, CFO sign, delay, relative level, upper edge, draw order,
# stock EOM position, released blocks, stock errors on returned payload.
PANEL = [
    ('low-29126412', 1, 2, -6, 2700, 1, 320, 9, 24),
    ('low-29126415', -1, 2, 0, 2700, 2, 280, 8, 50),
    ('low-29126416', 1, .5, 6, 2700, 2, 320, 9, 16),
    ('low-29126417', -1, 1, 6, 2350, 1, 208, 6, 21),
    ('low-29126423', -1, 1, 0, 2700, 2, -1, 1, 0),
    ('high-29126423', -1, 1, 0, 2700, 2, 384, 11, 0),
    ('high-34126403', 1, .5, 6, 2700, 2, -1, 4, 23),
    ('low-34126403', 1, .5, 6, 2700, 2, -1, 0, 0),
]


def difference(ref, a, b):
    if a[0] != b[0]:
        raise ValueError('state changed')
    if len(a[1]) != len(b[1]) or len(a[1]) > len(ref):
        raise ValueError('unexpected return length')
    errors = [sum((x ^ y).bit_count() for x, y in zip(ref, row[1])) for row in (a, b)]
    words = sorted({i//5 for i, (x, y) in enumerate(zip(a[1], b[1])) if x != y})
    return errors, words, bool(words and not a[0][2])


def check(case, out, trace):
    tag, *_, end, blocks, expected = case
    ref = bytes.fromhex(out.splitlines()[0])
    a, b = parse(out)
    errors, words, veto = difference(ref, a, b)
    if a[0] != [1, int(blocks > 0), int(end >= 0), end, blocks]:
        raise ValueError('stock state mismatch')
    if len(a[1]) != (end//8 if end >= 0 else blocks*5) or errors[0] != expected:
        raise ValueError('stock return mismatch')
    votes = []
    for line in trace.splitlines():
        kind, i, n, valid, changed, *_ = line.split()
        if kind != 'Joint':
            raise ValueError('unexpected trace')
        votes.append(tuple(map(int, [i, n, valid, changed])))
    target = tag == 'high-34126403'
    want = [(3, 1, 1, 1)] if target else [(5, 4, 1, 0)] if tag == 'low-29126417' else []
    if votes != want or words != ([3] if target else []) or veto != target:
        raise ValueError('vote or fragment outcome changed')
    if errors[1] != (0 if target else expected):
        raise ValueError('trial error count changed')
    print(tag, end, len(a[1]), errors, votes, 'fragment veto' if veto else 'unchanged')
    return veto


def main():
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        exe = d/'pair'
        build(exe)
        for case in PANEL:
            tag, sign, delay, level, hi, order, *_ = case
            snr, seed = tag.split('-')
            args = [exe, seed, 'short', 8 if snr == 'high' else -3,
                    75*sign, 20*sign, delay, level, 300, hi, 'dual', 'both', order, d/'wave']
            p = subprocess.run(list(map(str, args)), text=True, check=True,
                               capture_output=True, timeout=220)
            check(case, p.stdout, p.stderr)


if __name__ == '__main__':
    main()
