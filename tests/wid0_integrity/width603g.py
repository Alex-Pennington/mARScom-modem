# SPDX-License-Identifier: GPL-3.0-or-later
"""Full paired scratch receivers, native factor 2. No truth in the receiver."""
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
import ramp603b as ramp

ANCHORS = {29120103: 5, 29120105: 17, 29120106: 0}
FRESH = (29120107, 29120108, 29120109, 29120110)
ROOT = Path(__file__).resolve().parents[2]


def build(out, variant=32, transform=None):
    src = Path('third_party/m110-modem/src/m110d')
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD:'+str(src)],
                                   cwd=ROOT, text=True).strip() == ramp.NATIVE
    assert not subprocess.check_output(['git', 'status', '--porcelain', '--', src], cwd=ROOT)
    shutil.copytree(ROOT/src, out/'m110d')
    f = out/'m110d/appd_walsh.h'
    once = ramp.timing.b.once
    s = once(ramp.timing.b.CPP, '  auto r=AppDRx', '  auto start=std::clock();\n  auto r=AppDRx')
    s = once(s, '  bool id=', r'''
  double cpu=double(std::clock()-start)/CLOCKS_PER_SEC;
  std::ifstream status("/proc/self/status");
  std::string key;
  long peak=0;
  while(status>>key) if(key=="VmHWM:"){ status>>peak; break; }
  std::fprintf(stderr,"USAGE %.6f %ld\n",cpu,peak);
  bool id=''')
    (out/'test.cpp').write_text('#include <ctime>\n#include <string>\n'+s)
    for width in (24, variant):
        if width == variant and transform is not None:
            f.write_text(transform(f.read_text()))
        if width == 32:
            f.write_text(once(f.read_text(), 'states = 64, width = 24;', 'states = 64, width = 32;'))
        subprocess.run(['g++', '-std=c++17', '-O2', '-ffp-contract=off', '-pthread',
                        '-DM110D_WALSH_FING_THR=2.0', '-I'+str(out), out/'test.cpp',
                        '-o', out/str(width)], check=True)


def observe(out, width, wave, bits):
    r = ramp.invoke(out/str(width), wave)
    usage, = [s.split() for s in r.stderr.splitlines() if s.startswith('USAGE ')]
    cpu, rss = float(usage[1]), int(usage[2])
    assert cpu > 0 and rss > 0
    got = ramp.timing.b.parse_result(r.stdout)
    errors = -1
    if bits is not None and got[:4] == [1, 1, 1, 240]:
        data = np.unpackbits(np.frombuffer(bytes.fromhex(got[-1]), dtype=np.uint8))
        assert len(data) == 240
        errors = int((data != bits).sum())
    label = 'M' if not got[2] else ('E' if errors == 0 else 'W')
    return label, errors, cpu, rss, got


def run(out):
    gains = []
    harms = []
    changed_wrong = []
    cpu = {24: [], 32: []}
    peak = {24: [], 32: []}
    order = 0
    for seed in (*ANCHORS, *FRESH):
        bits, base, noise, start = ramp.fixture(out, out, seed)
        for arm in ([1] if seed in ANCHORS else [0, 1, -1, None]):
            signal = np.zeros_like(base) if arm is None else base
            if arm:
                signal = ramp.fourier(base, ramp.delay(len(base), start, arm))[0]
            wave = out/'wave'
            (signal+noise).tofile(wave)
            pair = {}
            for width in ((24, 32) if order%2 == 0 else (32, 24)):
                row = observe(out, width, wave, bits if arm is not None else None)
                pair[width] = row
                cpu[width].append(row[2])
                peak[width].append(row[3])
            order += 1
            a, b = pair[24], pair[32]
            print(seed, arm, a[:4], b[:4], 'same', a[-1] == b[-1], flush=True)
            if seed in ANCHORS:
                assert a[1] == ANCHORS[seed]
            if a[0] != 'E' and b[0] == 'E':
                gains.append((seed, arm))
            if ((a[0] == 'E' and b[0] != 'E') or (a[0] != 'W' and b[0] == 'W') or
                    (arm is None and (a[0], b[0]) != ('M', 'M'))):
                harms.append((seed, arm))
            if a[0] == b[0] == 'W' and a[-1] != b[-1]:
                changed_wrong.append((seed, arm))
    assert order == 19
    for width in cpu:
        print(width, 'CPU s', sum(cpu[width]), 'max KiB', max(peak[width]))
    print('gains', gains, 'harms', harms, 'changed_wrong', changed_wrong)
    print('preliminary', (29120105, 1) in gains and any(s in FRESH for s, _ in gains)
          and not harms and not changed_wrong)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    with TemporaryDirectory() as temp:
        out = Path(temp)
        ramp.build(ROOT, out)
        build(out)
        run(out)
