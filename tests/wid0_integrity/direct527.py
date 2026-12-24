# SPDX-License-Identifier: GPL-3.0-or-later
"""Inspect direct templates on three consecutive blocks at the independent lock.
The zero-delay capture always returns the untouched refined word."""
from pathlib import Path
import shutil
import subprocess
import os
import numpy as np
from entry527 import work, baseline, change, run, trials
import audit525
from audit525 import read, passes, bits, count
from admit527 import projected_list, profile

probe = Path('direct527')


def build():
    probe.mkdir(mode=0o700)
    for folder in ('m110d', 'channel'):
        shutil.copytree(work/folder, probe/folder)
    shutil.copyfile(work/'bench.cpp', probe/'bench.cpp')
    h = probe/'m110d/appd_walsh.h'
    code = change(h.read_text(), '        int force527=target527?std::stoi(std::getenv("FORCE527")):0;',
                  '        int force527=3;')
    code = change(code, '            if (recovery_delay)\n                refined = walsh_recover',
                  '            if (recovery_delay)std::abort();\n            refined = walsh_recover')
    code = change(code, '    auto score = [&](uint64_t word) {',
                  '    auto score = [&](uint64_t word) {\n        if(!delay)return 0.;')
    code = change(code, '    auto best = ranked.front();',
                  '    auto best = std::make_pair(0.,initial);')
    code = change(code, 'for (int i = 0; i < std::min(shortlist, static_cast<int>(ranked.size())); ++i)',
                  'for (int i = 0; delay && i < std::min(shortlist, static_cast<int>(ranked.size())); ++i)')
    h.write_text(code)
    subprocess.run(['g++', '-std=c++17', '-O2', '-static', '-ffp-contract=off', '-pthread',
                    f'-I{probe}', '-DM110D_WALSH_FING_THR=2.0', probe/'bench.cpp',
                    '-o', probe/'probe'], check=True)


def capture():
    t, order, seed, noise = list(trials('fresh'))[8]
    path = probe/str(seed)
    os.environ.update(PAYLOAD524=str(seed), NOISE526=str(noise), OUT525=str(path),
                      SHIFT524='0', INDEX527='7')
    digest, (_, truth, [stock]), _ = run([*t[:-1], '0'], order, path, exe=baseline/'probe')
    other, (_, ref, arms), logs = run([*t[:-1], '023'], order, path, True, probe/'probe')
    assert digest == other and digest.startswith('7a7e407847301afc') and truth == ref
    assert stock[2] and stock[3] == len(truth)*4
    assert all(a[:5] == stock[:5] and a[-1] == stock[-1] for a in arms)
    path.unlink()
    print(seed, stock[3], 'quality check', logs[:2], flush=True)
    return seed


def inspect(seed, index):
    audit525.root = probe
    z = read(seed, index)
    assert z.full[7] == 0 and z.stock == z.initial == z.union
    first, second = passes(z)
    original = np.union1d(first, second)
    added, _ = projected_list(z)
    combined = np.union1d(original, added)
    def summary(w):
        score = profile(z, w, z.y[1:2])[0]
        k = int(w[score.argmax()])
        ref = profile(z, np.array([z.truth]), z.y[1:2])[0, 0]
        return (z.truth in w, int((score > ref + 1e-10).sum()) + 1,
                (k ^ z.truth).bit_count(), k in second[::24], k in added[::24])
    print(index, 'stock errors', (z.initial ^ z.truth).bit_count(),
          'pass ranks', [count(bits(z.truth), ll) for ll in z.soft],
          'projection rank', int(np.flatnonzero(added == z.truth).item() % 24 + 1)
          if z.truth in added else None, 'present,forced rank,errors,refined/projected leader',
          summary(original), summary(combined), flush=True)


if __name__ == '__main__':
    if not (probe/'probe').exists():
        build()
    seed = capture()
    for index in (7, 6, 8):
        inspect(seed, index)
