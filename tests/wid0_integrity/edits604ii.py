# SPDX-License-Identifier: GPL-3.0-or-later
"""Retrospective anchor perturbations in an observer. No decision reads the edits."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import kit604hs
import midpoint604if as mid

ib = mid.ib
ANCHORS = {(40126412, 8): (41, 24), (40126433, 2): (0, 1),
           (40126433, 5): (0, 7), (4808118, 3): (0, 1), (4909261, 4): (0, 1)}


def build(dest):
    base = kit604hs.build

    def finish(path):
        current = kit604hs.instrument

        def edits(header, replace):
            current(header, replace)
            key = 'if (a == other604 &&'
            replace(header, key, r'''
        if (visits604 == 1 || visits604 == 7 || visits604 == 41*24+24) {
            for (int j = 0; j < 40; ++j) {
                auto edited = training;
                edited[(j+34)%40] ^= 1;
                std::fprintf(stderr,"Edit %ld %d %d %010llx %010llx %010llx %010llx\n",
                    (pos-in.start_sym)/(nsym*kWalshLen)-1,visits604,j,
                    emit604(edited),emit604(replay604(edited,corr)),
                    emit604(replay604(edited,mid604)),emit604(replay604(edited,raw604)));
            }
        }
        ''' + key)
        with patch.object(kit604hs, 'instrument', edits):
            base(path)
    with patch.object(kit604hs, 'build', finish):
        mid.build(dest)


def sensitivity(anchor, edits, truth):
    label, native, half, raw = anchor
    if raw != truth:
        raise ValueError('wrong raw anchor')
    if [r[0] for r in edits] != list(range(40)):
        raise ValueError('missing or out-of-order edit')
    if any(w ^ label != 1 << (39-j) for j, w, *_ in edits):
        raise ValueError('wrong edit')
    hits = [sum(row[k] == truth for row in edits) for k in (2, 3, 4)]
    paired = sum(a == b == truth for _, _, a, m, b in edits)
    shared = sum(a == m == b == truth for _, _, a, m, b in edits)
    raw_errors = [(b ^ truth).bit_count() for _, _, a, m, b in edits]
    return (native == raw, half == raw, *hits, paired, shared,
            min(raw_errors), max(raw_errors))


EXPECTED = {(40126412, 8): (False, False, 0, 0, 0, 0, 0, 13, 28),
            (40126433, 2): (False, False, 13, 13, 12, 11, 11, 0, 28),
            (40126433, 5): (False, True, 5, 5, 4, 4, 4, 0, 30),
            (4808118, 3): (True, True, 14, 40, 40, 14, 14, 0, 0),
            (4909261, 4): (True, True, 21, 25, 26, 18, 18, 0, 7)}


def report(seed, out, trace):
    ref = bytes.fromhex(out.splitlines()[0])
    results = {}
    for i in ib.EXPECTED[seed]:
        state, rank = ANCHORS[seed, i]
        n = state*24+rank
        rows = [s.split() for s in trace.splitlines()
                if s.startswith(('Edit ', 'View ', 'Half ')) and
                s.split()[1:3] == [str(i), str(n)]]
        v, = [p for p in rows if p[0] == 'View']
        h, = [p for p in rows if p[0] == 'Half']
        anchor = tuple(int(x, 16) for x in (v[3], v[4], h[3], v[5]))
        if anchor[0] >> 34 != state:
            raise ValueError('unexpected training state')
        edits = [(int(p[3]), *(int(x, 16) for x in p[4:])) for p in rows if p[0] == 'Edit']
        target = ref[5*i:5*i+5]
        if len(target) != 5:
            raise ValueError('partial word')
        results[i] = sensitivity(anchor, edits, int.from_bytes(target, 'big'))
        if results[i] != EXPECTED[seed, i]:
            raise ValueError('edit sensitivity mismatch')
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
