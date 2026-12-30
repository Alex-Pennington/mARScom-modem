# SPDX-License-Identifier: GPL-3.0-or-later
"""One fixed half-phase observer. Never feed a rescore into receiver state."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import kit604hs
import access604ib as ib

SEEDS = (40126412, 40126433, 4808118, 4909261)


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def midpoint(header, replace):
            current(header, replace)
            key = 'double carrier_phase = 0;'
            replace(header, key, key + '\n        double phase604 = 0;')
            key = 'const cplx compensate = std::polar(1.0, -carrier_phase);'
            replace(header, key, r'''
            if (!raw604.empty()) {
                const auto half = std::polar(1.0, -0.5*phase604);
                for (size_t k = 0; k < raw604[i].size(); ++k)
                    mid604[i][k] = raw604[i][k]*half;
            }
            ''' + key)
            key = 'decltype(corr) raw604(flat604 && nsym == 40 ? nsym : 0);'
            replace(header, key, key + '\n        decltype(corr) mid604(raw604.size());')
            key = 'carrier_phase = std::remainder(carrier_phase + wr * kWalshLen, 2 * M_PI);'
            replace(header, key, 'phase604 += wr * kWalshLen;\n            ' + key)
            key = 'if (a == other604 &&'
            replace(header, key, r'''
        std::fprintf(stderr, "Half %ld %d %010llx\n",
            (pos-in.start_sym)/(nsym*kWalshLen)-1,visits604,
            emit604(replay604(training,mid604)));
        ''' + key)
        with patch.object(kit604hs, 'instrument', midpoint):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        ib.build(dest)


def coverage(paths, halves, truth):
    if (len(paths) != 1536 or len(halves) != len(paths) or
            any(i != j+1 or n != i or v >> 34 != j//24
                for j, ((i, v, _, _), (n, _)) in enumerate(zip(paths, halves)))):
        raise ValueError('unmatched half-phase observations')
    correct = [(v >> 34, a == truth, b == truth)
               for (_, v, a, b), (_, w) in zip(paths, halves) if w == truth]
    return (len(correct), len({s for s, _, _ in correct}),
            sum(a for _, a, _ in correct), sum(b for _, _, b in correct),
            sum(not a and not b for _, a, b in correct),
            min((w ^ truth).bit_count() for _, w in halves))


EXPECTED = {(40126412, 8): (0, 0, 0, 0, 0, 6),
            (40126433, 2): (1075, 64, 1014, 1032, 5, 0),
            (40126433, 5): (73, 32, 56, 45, 6, 0),
            (4808118, 3): (1531, 64, 407, 1531, 0, 0),
            (4909261, 4): (630, 63, 360, 552, 47, 0)}


def report(seed, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in ib.EXPECTED[seed]:
        rows = [s.split() for s in trace.splitlines() if s.split()[1] == str(i)]
        paths = [(int(f[2]), *(int(w, 16) for w in f[3:])) for f in rows if f[0] == 'View']
        halves = [(int(f[2]), int(f[3], 16)) for f in rows if f[0] == 'Half']
        word = ref[5*i:5*i+5]
        if len(word) != 5:
            raise ValueError('not a complete payload word')
        results[i] = coverage(paths, halves, int.from_bytes(word, 'big'))
        if results[i] != EXPECTED[seed, i]:
            raise ValueError('midpoint mismatch')
        if seed == 40126412:
            truth = int.from_bytes(word, 'big')
            raw = [(v >> 34, (n-1)%24+1, (a ^ truth).bit_count(), (m ^ truth).bit_count())
                   for (n, v, a, b), (_, m) in zip(paths, halves) if b == truth]
            if raw != [(41, 24, 25, 28)]:
                raise ValueError('raw path changed')
            print('raw hit (state, rank, full errors, half errors)', raw)
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'half')
        for args in ib.inputs():
            seed = int(args[0])
            if seed in SEEDS:
                out, log, _ = ib.hy.paired(d/'half', args, d/'wave')
                ib.assess(seed, out, log)
                report(seed, out, log)
