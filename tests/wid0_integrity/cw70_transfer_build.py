# SPDX-License-Identifier: GPL-3.0-or-later
"""Build CW70 with the frozen receiver and two matched second-word fade settings."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin, replace
import cw59
import cw63
import cw70_build

FILES = cw70_build.FILES + ('cw70_transfer_build.py',)
SOURCE = 'c1c998e6716e482aa377052dfe0222cb60057183b148b3ecae0dab815ce8dbdf'


def render(main):
    parent = cw70_build.render(main)
    before, mark, after = parent.partition('    const auto begin = thread_ns();')
    before = replace(before, "cell.back() == '7'", "cell.back() == '4'")
    before = replace(before, "cell.back() == '8'", "cell.back() == '6'")
    before = replace(before, 'std::pow(10., -.3)', 'std::pow(10., shallow ? -.2 : -.3)')
    before = replace(before, 'std::pow(10., shallow ? -.35 : -.4)', 'std::pow(10., -.35)')
    out = before+mark+after
    check(mark and sha256(out.encode()).hexdigest() == SOURCE, 'CW70 transfer source')
    return out


def build(out, previous, observer, base, shadow, source):
    check(not out.exists() and all(not f.is_relative_to(ROOT)
                                  for f in (out, previous, observer, base, shadow, source)),
          'external build')
    cw63.pin_inputs(previous, previous/'pair')
    for folder, files, hashes in (
            (source, cw59.cw08.FILES, cw59.cw29.cw23.cw15.OBSERVER),
            (shadow, cw59.cw18.FILES, cw59.cw29.cw19.SHADOW),
            (base, cw59.cw49.FILES, cw59.cw58.PINS),
            (observer, cw59.FILES, cw63.cw61.PRIOR)):
        key = pin(folder, files)
        saved = (folder/'pin').read_text()
        check(saved == key or (folder == observer and saved == cw59.first_pin(key)), 'pin')
        for name, h in hashes.items():
            check(digest(folder/name) == h, 'input source')
    for name, h in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+name) == h and not git('status', '--porcelain', '--', name),
              name)
    main = render((previous/'main.cpp').read_text())
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    includes = (previous, observer, base, shadow, source, tree, HERE)
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in includes], out/'main.cpp', '-o', out/'pair'],
                   check=True, timeout=80)
    (out/'pin').write_text(pin(out, FILES)+' '+digest(out/'main.cpp'))


def key(build):
    tag = pin(build, FILES)+' '+SOURCE
    check(digest(build/'main.cpp') == SOURCE and tag == (build/'pin').read_text(), 'pin')
    return tag


if __name__ == '__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
