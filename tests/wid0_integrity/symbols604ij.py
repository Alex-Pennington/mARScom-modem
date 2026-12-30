# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace one training digit only, after coding. No data-symbol or output edits."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import kit604hs
from edits604ii import ANCHORS, mid, ib


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def observe(header, replace):
            current(header, replace)
            src = header.read_text()
            start = src.index('auto replay604 =')
            end = src.index('std::vector<std::vector<int>> shared604;', start)
            original = src[start:end]
            arg = 'const auto& corr)'
            digit = 'const int d = 2 * interleaved[2 * j] + interleaved[2 * j + 1];'
            if original.count(arg) != 1 or original.count(digit) != 1:
                raise ValueError('training block changed')
            modified = original.replace(arg, 'const auto& corr, int index=-1, int mask=0)')
            modified = modified.replace(digit, digit.replace('const int d', 'int d') +
                                        '\n                    if (j == index) d ^= mask;')
            replace(header, original, modified)
            key = 'if (a == other604 &&'
            replace(header, key, r'''
        if (visits604 == 1 || visits604 == 7 || visits604 == 41*24+24) {
            for (int j = 0; j < 40; ++j) for (int mask = 1; mask < 4; ++mask)
                std::fprintf(stderr, "Sub %ld %d %d %d %010llx %010llx %010llx\n",
                    (pos-in.start_sym)/(nsym*kWalshLen)-1,visits604,j,mask,
                    emit604(replay604(training,corr,j,mask)),
                    emit604(replay604(training,mid604,j,mask)),
                    emit604(replay604(training,raw604,j,mask)));
        }
        ''' + key)
        with patch.object(kit604hs, 'instrument', observe):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        mid.build(dest)


def measure(rows, truth):
    if [(j, m) for j, m, *_ in rows] != [(j, m) for j in range(40) for m in (1, 2, 3)]:
        raise ValueError('incomplete or reordered interventions')
    counts = [sum(row[k] == truth for row in rows) for k in (2, 3, 4)]
    pair = sum(a == b == truth for _, _, a, c, b in rows)
    by_index = [sum(b == truth for _, _, _, _, b in rows[3*j:3*j+3]) for j in range(40)]
    return (*counts, pair, tuple(by_index.count(h) for h in range(4)),
            tuple(i for i, n in enumerate(by_index) if not n))


EXPECTED = {(40126412, 8): (0, 0, 23, 0, (26, 7, 5, 2)),
            (40126433, 2): (42, 47, 49, 36, (17, 7, 6, 10)),
            (40126433, 5): (18, 49, 91, 17, (2, 6, 11, 21)),
            (4808118, 3): (93, 120, 120, 93, (0, 0, 0, 40)),
            (4909261, 4): (111, 116, 117, 110, (0, 1, 1, 38))}


def report(seed, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in ib.EXPECTED[seed]:
        state, rank = ANCHORS[seed, i]
        n = state*24+rank
        target = ref[5*i:5*i+5]
        if len(target) != 5:
            raise ValueError('partial word')
        truth = int.from_bytes(target, 'big')
        rows = [s.split() for s in trace.splitlines()
                if s.startswith(('Sub ', 'View ')) and s.split()[1:3] == [str(i), str(n)]]
        anchor, = [p for p in rows if p[0] == 'View']
        if int(anchor[3], 16) >> 34 != state or int(anchor[5], 16) != truth:
            raise ValueError('wrong raw anchor')
        swaps = [(int(p[3]), int(p[4]), *(int(x, 16) for x in p[5:]))
                 for p in rows if p[0] == 'Sub']
        results[i] = measure(swaps, truth)
        if results[i][:-1] != EXPECTED[seed, i]:
            raise ValueError('different symbol sensitivity')
        print(seed, i, results[i])
    return results


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        build(d/'trace')
        for args in ib.inputs():
            seed = int(args[0])
            if seed in mid.SEEDS:
                out, log, _ = ib.hy.paired(d/'trace', args, d/'wave')
                ib.assess(seed, out, log)
                mid.report(seed, out, log)
                report(seed, out, log)
