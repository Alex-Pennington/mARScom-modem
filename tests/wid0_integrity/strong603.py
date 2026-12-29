# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate first-pass and rescored damage only on export-matched local replays."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from draw603 import reduced
from flat_receipts import MANIFEST, image
from order523 import change, run
from payload_audit import group
from pool_worker import score


def build():
    dest = Path('strong603')
    shutil.copytree('order523', dest, ignore=shutil.ignore_patterns('probe'))
    path = dest/'m110d/appd_walsh.h'
    key = '        if (weak_block && v != refined) break;'
    path.write_text(change(path.read_text(), key, r"""
        std::fprintf(stderr,"passes %d %.9f %d ",int(use_predict),bq,alt_wins);
        for(int bit:v) std::fputc('0'+bit,stderr);
        std::fputc(' ',stderr);
        for(int bit:refined) std::fputc('0'+bit,stderr);
        std::fputc('\n',stderr);
"""+key))
    subprocess.run(['g++', '-std=c++17', '-O2', '-pthread', '-static', '-s', '-ffp-contract=off',
                    '-Wl,--build-id=none', '-Istrong603', '-DM110D_WALSH_FING_THR=2.0',
                    dest/'bench.cpp', '-o', dest/'probe'], check=True)


def bits(data):
    return ''.join(f'{v:08b}' for v in bytes.fromhex(data))


def test(root):
    files = image(root, MANIFEST)
    for order, suffix in enumerate(('arm64', 'x86_64'), 1):
        rows = [r for i in range(648, 675)
                for r in json.loads(files[f'39-{suffix}/results/batch-{i:04d}.json'])[2]]
        assert len(rows) == 432 and all(group(r[0]) == 'strong' for r in rows)
        for bad in (r for r in rows if score(r) == 'WWW'):
            exact = next(r for r in rows if r[0][1:] == bad[0][1:] and score(r) == 'EEE'
                         and r[2][0][5] == 0)
            for row in [bad, exact]:
                t, truth, (a, b) = reduced(row)
                with TemporaryDirectory() as tmp:
                    _, replica, log = run(t, order, Path(tmp)/'audio', exe=Path('strong603/probe'))
                if replica != reduced(row):
                    print(t[0], 'unmatched')
                    continue
                assert a == b and a[5] == 0
                passes = [s.split()[2:] for s in log if s.startswith('passes 0 ')]
                # Undo the six-bit circular encoder offset exactly as appd_walsh.h does.
                passes = [(q, alt, v[-6:]+v[:-6], w[-6:]+w[:-6]) for q, alt, v, w in passes]
                want, got = bits(truth), bits(a[-1])
                assert ''.join(r[3] for r in passes)[:len(want)] == got
                print(t[0], score(row), 'block, quality, alternate, first errors, final errors')
                for i, (q, alt, v, w) in enumerate(passes):
                    ref = want[40*i:40*i+40]
                    errors = [sum(x != y for x, y in zip(ref, z)) for z in (v, w)]
                    if any(errors):
                        print(i, q, alt, *errors)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    build()
    test(Path(sys.argv[1]))
