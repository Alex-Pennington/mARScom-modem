"""Test the higher-gain saturation boundary without increasing soft gain."""
import math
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
    anchor = 'demap_frames(all_symbols, 0, all_symbols.size() / pattern_len, phase_offset, opts, soft_bits);'
    assert code.count(anchor) == 1
    trace = r"""
        if (config_.bps == 150 && all_symbols.size() == 36959) {
            int cap = std::stoi(std::getenv("CAP908"));
            size_t changed = 0;
            for (auto &v : soft_bits) {
                int limited = std::clamp(int(v), -cap, cap);
                changed += limited != v;
                v = static_cast<soft_bit_t>(limited);
            }
            std::fprintf(stderr, "C908 %.9g %d %zu %zu\n",
                         opts.snr_db, cap, soft_bits.size(), changed);
        }
"""
    path.write_text('#include <cstdio>\n#include <cstdlib>\n#include <string>\n'
                    +code.replace(anchor, anchor+trace))
    exe = d/'observer'
    subprocess.run(['g++','-O2','-std=c++17','-D_USE_MATH_DEFINES','-I.','-Isrc',
                    '-pthread','-fno-fast-math','-ffp-contract=off','m110a_rx/main.cpp',
                    'api/modem_rx.cpp','api/modem_tx.cpp','-o',exe],
                   cwd=d, check=True, timeout=240)
    return exe


def run(root, d):
    exe = build(root, d)
    for kind, truth, iq in sources(root, d):
        low, high = (7.38282585,8.56093502) if kind == 'noise' else (8.15492821,9.65988541)
        limit = math.floor(127*10**((low-high)/10))
        for cap in (127, limit):
            fields, raw, errors, log = decode(exe, d, iq, truth,
                                             env=dict(os.environ, CAP908=str(cap)))
            (actual, bound, total, changed), = [s.split()[1:] for s in log.splitlines()
                                                if s.startswith('C908 ')]
            print(kind, actual, bound, total, changed, errors, flush=True)
            assert abs(float(actual)-low) < .00001 and int(bound) == cap
            assert int(total) == 18460
            if cap == 127:
                assert int(changed) == 0 and raw == truth
                assert fields['start_s'] == '0.505' and fields['end_s'] == '16.505'
                assert fields['quality_db'] == '35.9'
                assert fields['block_quality_min_db'] == ('0.8' if kind == 'noise' else '40.0')
                assert fields['snr_db'] == ('10.0' if kind == 'noise' else '11.6')
                baseline = fields
            else:
                assert int(changed) > 0 and fields == baseline


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(), Path(tmp))
