"""Factor the repeat and first-stage caps at a fixed 150S playback estimate."""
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
    demap = r"""
        if (config_.bps == 150 && all_symbols.size() == 36959) {
            int cap = std::stoi(std::getenv("FIRST910"));
            size_t changes = 0;
            for (auto &v : soft_bits) {
                int clipped = std::clamp(int(v), -cap, cap);
                changes += clipped != v;
                v = static_cast<soft_bit_t>(clipped);
            }
            std::fprintf(stderr,"F910 %.9g %zu\n",opts.snr_db,changes);
        }
"""
    repeat = r"""
        if (config_.bps == 150 && rep == 4) {
            int cap = std::stoi(std::getenv("SUM910"));
            size_t changes = 0;
            for (auto &v : combined) {
                int clipped = std::clamp(int(v), -cap, cap);
                changes += clipped != v;
                v = static_cast<int8_t>(clipped);
            }
            std::fprintf(stderr,"R910 %zu %zu\n",combined.size(),changes);
        }
"""
    path.write_text('#include <cstdio>\n#include <cstdlib>\n#include <string>\n'
                    +code.replace(first, first+demap).replace(last, repeat+last))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],
                   cwd=d, check=True, timeout=240)
    return exe


def run(root, d):
    exe = build(root, d)
    for kind, truth, iq in sources(root, d):
        limit, expected, low = (96,16562,7.38282585) if kind == 'noise' else (89,17336,8.15492821)
        for first in (127, limit):
            env = dict(os.environ, FIRST910=str(first), SUM910=str(limit))
            fields, _, errors, log = decode(exe, d, iq, truth, env=env)
            (snr, changed), = [s.split()[1:] for s in log.splitlines() if s.startswith('F910 ')]
            sums = [tuple(map(int,s.split()[1:])) for s in log.splitlines() if s.startswith('R910 ')]
            count, edits = map(sum, zip(*sums))
            print(kind, first, limit, snr, changed, len(sums), count, edits, errors, flush=True)
            assert abs(float(snr)-low) < .00001 and int(changed) == (0 if first == 127 else expected)
            assert 0 < edits <= count
            assert fields['start_s'] == '0.505' and fields['end_s'] == '16.505'
            assert fields['quality_db'] == '35.9'
            assert fields['block_quality_min_db'] == ('0.8' if kind == 'noise' else '40.0')
            assert fields['snr_db'] == ('10.0' if kind == 'noise' else '11.6')
            if first == 127:
                baseline = fields
            else:
                assert fields == baseline


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
