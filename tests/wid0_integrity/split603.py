# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic intervention on two proposals only. No receiver policy."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from draw603 import reduced
from flat_receipts import MANIFEST, image
from order523 import change, run
from payload_audit import block_errors
from pool_worker import score


def build():
    dest = Path('split603')
    shutil.copytree('order523', dest, ignore=shutil.ignore_patterns('probe'))
    p = dest/'m110d/appd_walsh.h'
    p.write_text(change(p.read_text(), 'if(cv<=0){blocked++;return original;}', '''
            if(cv<=0 && (mask603 & (1 << (changes-1)))){blocked++;return original;}'''))
    p = dest/'bench.cpp'
    p.write_text('inline unsigned mask603;\n'+change(p.read_text(), 'draw_order=std::stoi(argv[12]);',
                 'draw_order=1; mask603=std::stoul(argv[12]);'))
    subprocess.run(['g++', '-std=c++17', '-O2', '-pthread', '-static', '-s', '-ffp-contract=off',
                    '-Wl,--build-id=none', '-Isplit603', '-DM110D_WALSH_FING_THR=2.0',
                    dest/'bench.cpp', '-o', dest/'probe'], check=True)


def test(root):
    files = image(root, MANIFEST)
    rows = [r for i in range(648) for r in
            json.loads(files[f'39-arm64/results/batch-{i:04d}.json'])[2]]
    target = rows[2289]
    assert target[0][0] == 4802289
    # First same-cell stable exact, then first independent dual-veto row with a change.
    stable = next(r for r in rows if score(r) == 'EEE' and r[0][1:] == target[0][1:])
    other = next(r for r in rows if r[0][0] != 4802289 and r[2][1][6:8] == [2, 2]
                 and r[2][0][3] == r[2][1][3] == len(r[1])*4 and r[2][0][-1] != r[2][1][-1])
    for row in (target, stable, other):
        t, truth, (stock, pred) = reduced(row)
        traces = []
        with TemporaryDirectory() as tmp:
            for mask in [3, 0, 1, 2]:
                trace = run(t, mask, Path(tmp)/'audio', replay=mask != 3, exe=Path('split603/probe'))
                fingerprint, replica, log = trace
                if mask == 3:
                    assert replica == reduced(row)
                    print(t[0], 'proposals', [s.split()[2:] for s in log if s.startswith('edit ')])
                else:
                    assert fingerprint == traces[0][0] and log == traces[0][2]
                traces.append(trace)
                a, p = replica[2]
                assert a == stock and p[:7] == pred[:7] and p[3] == len(truth)*4
                if mask == 0:
                    assert p == stock
                print(t[0], mask, score(replica), [(i, old, new) for i, (old, new, _, _) in
                      enumerate(block_errors(truth, a[-1], p[-1])) if old or new])
        base, both, first, second = [int(z[1][2][1][-1], 16) for z in
                                    (traces[1], traces[0], traces[2], traces[3])]
        print('disjoint', not ((base ^ first) & (base ^ second)),
              'additive', both == (base ^ first ^ second))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    build()
    test(Path(sys.argv[1]))
