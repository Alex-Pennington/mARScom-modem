"""Localize repeat clipping with complementary intervals on the same input."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from play903 import sources, decode


def build(root, d):
    src = root/'third_party/m110-modem'
    for sub in ('src','api','m110a_rx'):
        shutil.copytree(src/sub, d/sub)
    path = d/'src/modem/m110a_codec.h'
    code = path.read_text()
    first = 'demap_frames(all_symbols, 0, all_symbols.size() / pattern_len, phase_offset, opts, soft_bits);'
    last = 'return combined;'
    assert code.count(first) == code.count(last) == 1
    trace = r"""
        if (config_.bps == 150)
            std::fprintf(stderr,"F914 %.9g %zu\n",opts.snr_db,all_symbols.size());
"""
    repeat = r"""
        if (config_.bps == 150 && rep == 4) {
            static int block = 0;
            bool active = block == 7;
            int start = std::stoi(std::getenv("START914"));
            int stop = std::stoi(std::getenv("STOP914"));
            int cap = active ? std::stoi(std::getenv("CAP914")) : 127;
            int changes = 0;
            std::fprintf(stderr,"V914");
            for (auto v : combined) std::fprintf(stderr," %d",int(v));
            std::fprintf(stderr,"\n");
            for (int i=start; i<stop; ++i) {
                auto &v = combined.at(i);
                int clipped = std::clamp(int(v), -cap, cap);
                changes += clipped != v;
                v = static_cast<int8_t>(clipped);
            }
            std::fprintf(stderr,"B914 %d %zu %d %d\n",block++,combined.size(),cap,changes);
        }
"""
    path.write_text('#include <cstdio>\n#include <cstdlib>\n#include <string>\n'
                    +code.replace(first, first+trace).replace(last, repeat+last))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],
                   cwd=d, check=True, timeout=240)
    return exe


def measure(root, d, exe, intervals, cache=None):
    for kind, truth, iq in sources(root, d):
        limit, low, expected = (96,7.38282585,71) if kind == 'noise' else (89,8.15492821,180)
        total = 0
        reference = None
        for start, stop in intervals:
            env = dict(os.environ, START914=str(start), STOP914=str(stop), CAP914=str(limit))
            fields, _, errors, log = decode(exe, d, iq, truth, env=env)
            (snr, n), = [s.split()[1:] for s in log.splitlines() if s.startswith('F914 ')]
            assert abs(float(snr)-low) < .00001 and int(n) == 36959
            rows = [tuple(map(int,s.split()[1:])) for s in log.splitlines() if s.startswith('B914 ')]
            assert len(rows) == 26
            for j, (index, size, cap, count) in enumerate(rows):
                assert index == j and size == 180
                assert cap == (limit if j == 7 else 127)
                assert 0 <= count <= size and (cap < 127 or count == 0)
            changed = sum(r[3] for r in rows)
            total += changed
            print(kind, start, stop, snr, changed, errors, flush=True)
            assert fields['start_s'] == '0.505' and fields['end_s'] == '16.505'
            assert fields['quality_db'] == '35.9'
            assert fields['block_quality_min_db'] == ('0.8' if kind == 'noise' else '40.0')
            assert fields['snr_db'] == ('10.0' if kind == 'noise' else '11.6')
            vectors = [bytes(int(v) & 255 for v in line.split()[1:])
                       for line in log.splitlines() if line.startswith('V914 ')]
            assert len(vectors) == 26 and all(len(v) == 180 for v in vectors)
            current = fields, b''.join(vectors)
            if reference is None:
                reference = current
                if cache is not None:
                    with (cache/kind).open('xb') as f:
                        f.write(truth+current[1])
            assert reference == current
        if intervals == [(0,90),(90,180)]:
            assert total == expected


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        root, d = Path(sys.argv[1]).resolve(), Path(tmp)
        measure(root, d, build(root, d), [(0,90),(90,180)],
                Path(sys.argv[2]).resolve() if len(sys.argv)>2 else None)
