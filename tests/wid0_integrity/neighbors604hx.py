# SPDX-License-Identifier: GPL-3.0-or-later
"""Count one-bit neighbors of distinct rescorings, never receiver decisions."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from views604hw import PROBES, build, report


def expand(words):
    originals = set(words)
    if any(type(x) is not int or not 0 <= x < 2**40 for x in originals):
        raise ValueError("expected 40-bit words")
    parents = Counter()
    for x in originals:
        for i in range(40):
            candidate = x ^ (1 << i)
            if candidate not in originals:
                parents[candidate] += 1
    supported = {w for w, n in parents.items() if n >= 2}
    return originals, parents, supported


def measure(words, truth):
    old, new, keep = expand(words)
    return (len(old), len(new), len(keep), truth in old, new[truth],
            truth in old or truth in keep)


def check(spec, out, trace):
    report(spec, out, trace)
    case, i, errors, _ = spec
    paired = [line.split()[4:] for line in trace.splitlines()
              if line.startswith(f'View {i} ')]
    native, raw = zip(*[(int(x, 16), int(y, 16)) for x,y in paired])
    common = [x for x,y in zip(native, raw) if x == y]
    truth = int(out.splitlines()[0][10*i:10*i+10], 16)
    values = [measure(pool, truth) for pool in (native, raw, common)]
    if errors[1] == 0 and not all(x[3] and x[5] for x in values):
        raise ValueError('positive control lost')
    print(case[0], 'compensated, raw, shared', values)
    return values


def main(saved=None):
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        exe = d/'views'
        if saved is None:
            build(exe)
        for spec in PROBES:
            seed, *args, order = spec[0]
            if saved is not None:
                out, trace = [(Path(saved)/f'{seed}.{suffix}').read_text()
                              for suffix in ('out', 'err')]
            else:
                cmd = [exe, seed, 'short', *args, 'both', order, d/'wave']
                p = subprocess.run(list(map(str, cmd)), capture_output=True,
                                   text=True, check=True, timeout=220)
                out, trace = p.stdout, p.stderr
            check(spec, out, trace)


if __name__ == '__main__':
    main(*sys.argv[1:])
