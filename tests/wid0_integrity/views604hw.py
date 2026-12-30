# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace pre-agreement observations. Score truth only outside the receiver."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import subprocess
import kit604hs
import kit604ht
from screen604ht import parse, SELECTED, CASES

# Selected controls and the two unresolved payload words in 604ht.
PROBES = [(SELECTED[4], 7, (17, 17), 120), (SELECTED[1], 2, (45, 23), 36),
          (SELECTED[0], 2, (19, 0), 35), (CASES[3], 2, (10, 0), 71)]


def build(path):
    original = kit604hs.instrument
    def log(header, replace):
        original(header, replace)
        replace(header, 'if (a == replay604(training, raw604) &&', r'''
        auto other604 = replay604(training, raw604);
        auto emit604 = [](const auto& bits) {
            unsigned long long w = 0;
            for (int j = 0; j < 40; ++j)
                w = (w << 1) | bits[(j + 34) % 40];
            return w;
        };
        std::fprintf(stderr, "View %ld %d %010llx %010llx %010llx\n",
            (pos-in.start_sym)/(nsym*kWalshLen)-1, visits604,
            emit604(training), emit604(a), emit604(other604));
        if (a == other604 &&''')
    with patch.object(kit604hs, 'instrument', log):
        kit604ht.build(path)


def stats(rows, truth):
    if [r[0] for r in rows] != list(range(1, 1537)):
        raise ValueError('missing or reordered observations')
    train, native, raw = zip(*(r[1:] for r in rows))
    jointly = [a for a,b in zip(native,raw) if a == b]
    common = set(native).intersection(raw)
    def counts(values):
        return (len(set(values)), sum(x == truth for x in values),
                min(((x ^ truth).bit_count() for x in values), default=None))
    return [counts(v) for v in (train, native, raw, common, jointly)]


def shortlist(rows, truth):
    # Post-hoc access bound only. Preserve all ties crossing each budget.
    counts = Counter(x for _, _, x, y in rows if x == y)
    result = []
    for k in (1, 8, 16, 32):
        if not counts:
            result.append((0, None))
            continue
        floor = counts.most_common(k)[-1][1]
        keep = [x for x in counts if counts[x] >= floor]
        result.append((len(keep), min((x ^ truth).bit_count() for x in keep)))
    return result


def report(spec, out, trace):
    case, i, errors, count = spec
    ref = bytes.fromhex(out.splitlines()[0])
    arms = parse(out)
    if arms[0][0] != arms[1][0] or tuple(a[2] for a in arms) != errors:
        raise ValueError('receiver changed')
    target = ref[5*i:5*i+5]
    if len(target) != 5:
        raise ValueError('partial word')
    rows = []
    for line in trace.splitlines():
        f = line.split()
        if f[0] == 'View' and int(f[1]) == i:
            rows.append((int(f[2]), *(int(x, 16) for x in f[3:])))
    result = stats(rows, int.from_bytes(target, 'big'))
    if result[-1][0] != count or (not errors[1] and not result[-1][1]):
        raise ValueError('shared count or positive control mismatch')
    print(case[0], i, result, shortlist(rows, int.from_bytes(target, 'big')), flush=True)
    return result


def main():
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        exe = d/'views'
        build(exe)
        for spec in PROBES:
            seed, *args, order = spec[0]
            cmd = [exe, seed, 'short', *args, 'both', order, d/'wave']
            p = subprocess.run(list(map(str, cmd)), capture_output=True,
                               text=True, check=True, timeout=220)
            report(spec, p.stdout, p.stderr)


if __name__ == '__main__':
    main()
