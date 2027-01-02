# SPDX-License-Identifier: GPL-3.0-or-later
"""CW71. Translate the additive sweep only, never the receiver or acquisition."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin, replace
import cw71_build as fixed

FILES = fixed.FILES + ('cw71_lock_build.py',)
SOURCE = '269732d45b307fcea4104fa4b37a50b8ca5889aca36c8910156223a4b46b3320'


def render(main):
    body, anchor, rx = main.partition('    const auto begin = thread_ns();')
    check(anchor and rx, 'receiver anchor')
    body = replace(body, 'cell.substr(0, cell.size()-2)',
                   "cell.substr(0, cell.find('_'))")
    body = replace(body, "position == 'l' ? 13952 : 1920",
                   "std::stoi(cell.substr(cell.find('_')+1, cell.size()-cell.find('_')-3))")
    body = replace(body, "(position != 'l' && position != 'e')",
                   "(start < 0 || (position != 'r' && position != 'i'))")
    body = replace(body, '+= 0.08*edge*std::cos(phase);',
                   "+= (position == 'r' ? 0.08 : -0.08)*edge*std::cos(phase);")
    return body+anchor+rx


def build(out, previous, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    fixed.key(previous)
    for folder, files, hashes in (
            (source, fixed.cw08.FILES, fixed.cw29.cw23.cw15.OBSERVER),
            (observer, fixed.cw18.FILES, fixed.cw29.cw19.SHADOW),
            (base, fixed.cw49.FILES, fixed.cw58.PINS)):
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files),
              'input pin')
        for f, h in hashes.items():
            check(digest(folder/f) == h, 'source drift')
    for f, h in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+f) == h and not git('status', '--porcelain', '--', f), f)
    main = render((previous/'main.cpp').read_text())
    check(sha256(main.encode()).hexdigest() == SOURCE, 'translated sweep')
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
    return pin(folder, FILES+('cw71.py', 'cw71_lock.py'))


if __name__ == '__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
