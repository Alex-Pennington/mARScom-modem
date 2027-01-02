# SPDX-License-Identifier: GPL-3.0-or-later
"""CW71. Timing controls for the unchanged CW49 receiver."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin, replace
import cw08
import cw18
import cw29
import cw49
import cw58

FILES = cw49.FILES + ('cw58.py', 'cw71_build.py')
SOURCE = 'c7f0113925d5fe5ba4806255ba277349fcd213341798bef9d1e2529081e2d74e'


def render(main):
    body, marker, rx = main.partition('    const auto begin = thread_ns();')
    check(marker and rx, 'receiver anchor')
    # Change only the stimulus, keeping both original header types intact.
    audio = replace((HERE/'cw49_controls.inc').read_text(),
                    'single ? 1 : 3;', 'single ? 1 : (mode.substr(1) == "votes" ? 9 : 3);')
    body = replace(body, '#include "cw49_controls.inc"', audio)
    body = replace(body, '    const bool partial = std::string(argv[2]) == "partial";',
                   '''    const std::string cell = argv[2];
    if (cell.size() < 3 || cell[cell.size()-2] != '-') return 2;
    const char position = cell.back();
    const bool partial = false;''')
    body = replace(body, 'partial ? "combined" : argv[2]', 'cell.substr(0, cell.size()-2)')
    body = replace(body, 'if (mode == "lsingle" ||',
                   'if (mode == "lvotes" || mode == "svotes" || mode == "lsingle" ||')
    body = replace(body, '        FILE* f =', '''        if (position != 'p') {
            const int start = position == 'l' ? 13952 : 1920;
            if ((position != 'l' && position != 'e') || int(audio.size()) < start+1536)
                return 8;
            for (int i = 0; i < 1536; ++i) {
                const double t = i;
                const double edge = std::min({1., t/96., (1535.-t)/96.});
                const double phase = 0.73+cw01::tau*(1734.+120.*t/1535.)*t/9600.;
                audio[start+i] += 0.08*edge*std::cos(phase);
            }
        }
        FILE* f =''')
    return body+marker+rx


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in (
            (source, cw08.FILES, cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw29.cw19.SHADOW),
            (base, cw49.FILES, cw58.PINS)):
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files),
              'input pin')
        for f, h in hashes.items():
            check(digest(folder/f) == h, 'source drift')
    for f, h in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+f) == h and not git('status', '--porcelain', '--', f), f)
    main = render((base/'main.cpp').read_text())
    check(sha256(main.encode()).hexdigest() == SOURCE, 'CW71 generator')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in (base, observer, source, tree, HERE)],
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def key(folder):
    check(not folder.is_relative_to(ROOT) and digest(folder/'main.cpp') == SOURCE
          and (folder/'pin').read_text() == pin(folder, FILES), 'build drift')
    return pin(folder, FILES+('cw71.py',))


if __name__ == '__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
