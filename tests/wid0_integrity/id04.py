# SPDX-License-Identifier: GPL-3.0-or-later
"""Read preamble contributions from unaltered CW09 samples."""
from pathlib import Path
import json
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import replace, digest
from cw05 import parse

RX = 'third_party/m110-modem/src/m110d'
HASHES = {
    'dual': '15237ab524c755bc437b36f74945ec035618d47ef0d06f4d1a41d291697107fb',
    'early': 'f2cf0baece782820af383e382301d867a5a7869be0fe0b2ad8ca933d6a8444c6',
    'late': '14d7ff54920ef1561762925f0d0394ca878289b2324e8da494b4f63f48ad7252',
    'full': '1a21fd95460dcd4bd1ffed44b1e59c9153fb32a2f7adce0347906487bef278f6',
}


def build(out):
    def git(*args):
        return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
    check(git('rev-parse', 'HEAD:'+RX) == PINS[RX] and not git('status', '--porcelain', '--', RX), 'pin')
    (out/'m110d').mkdir(parents=True)
    rx = (ROOT/RX/'appd_rx.h').read_text()
    for anchor, extra in (
        ('    bool read_preamble(RxResult& r, bool rake = false) {',
         r'        std::printf("read %d %ld %d\n", int(rake), t0_, nfixed_);'),
        ('            bool ok = count_from_bits(b, cnt);',
         r'''            std::printf("frame %ld %.6f %.6f %d %d %d\n", m, t, q, b, int(ok), ok ? cnt : -1);
            int raw4 = 0;'''),
        ('                for (int d = 0; d < 4; d++) wid_sc[s][d] += sc[d];',
         '                raw4 = raw4*4+int(std::max_element(sc, sc+4)-sc);'),
        ('            seen.push_back({sf, cnt});', r'            std::printf("field %d\n", raw4);'),
        ('        r.wid_votes = (int)seen.size();', r'        std::printf("pool %d %d\n", d, r.wid_votes);'),
        ('    bool read_joint_walsh_preamble(RxResult& r) {', '        std::puts("joint");')):
        rx = replace(rx, anchor, anchor+'\n'+extra)
    (out/'m110d/appd_rx.h').write_text(rx)
    prev = (HERE/'cw05.inc').read_text()
    printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
    main = r'''#include "m110d/appd_rx.h"
#include <cstdio>
using namespace m110d;
constexpr int kSampleRate = 9600;
int main() {
    std::vector<double> audio(31232);
    if (std::fread(audio.data(), sizeof(double), audio.size(), stdin) != audio.size()
        || std::fgetc(stdin) != EOF || std::ferror(stdin)) return 2;
    auto r = AppDRx(RxOptions{}).run(audio, kSampleRate);
'''+printer+'    print(0, 0, r);\n}\n'
    (out/'main.cpp').write_text(main)
    subprocess.run(['g++', '-std=c++17', '-static', '-O2', '-ffp-contract=off', '-pthread',
                    '-I'+str(out), '-I'+str((ROOT/RX).parent), out/'main.cpp', '-o', out/'observe'],
                   check=True, timeout=55)
    (out/'pin').write_text(fingerprint(out))


def fingerprint(out):
    return ' '.join(digest(x) for x in (Path(__file__), HERE/'cw05.inc', out/'main.cpp',
                                        out/'m110d/appd_rx.h', out/'observe'))


def collect(out, old, verify):
    key = fingerprint(out)
    check(key == (out/'pin').read_text(), 'build')
    for m, h in HASHES.items():
        src = old/f'26126606-{m}'
        _, n, mode, sha, rows = json.loads((src/'row.json').read_text())
        check((n, mode, sha) == (26126606, m, h) and digest(src/'wave') == h, 'wave')
        dest = out/(m+'.json')
        if not verify and not dest.exists():
            with (src/'wave').open('rb') as f:
                lines = subprocess.check_output([out/'observe'], stdin=f, text=True, timeout=15).splitlines()
            tmp = dest.with_suffix('.part')
            with tmp.open('x') as f:
                json.dump([key, sha, lines], f)
            tmp.rename(dest)
        k, s, lines = json.loads(dest.read_text())
        check((key, sha) == (k, s) and parse(lines[-1]) == parse(rows[1]), 'stock changed')
        print(m, *lines[:-1], sep='\n')


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    check(not out.is_relative_to(ROOT), 'external output')
    if sys.argv[2] == 'build':
        check(not out.exists(), 'fresh build')
        build(out)
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        collect(out, Path(sys.argv[2]), bool(sys.argv[3:]))
