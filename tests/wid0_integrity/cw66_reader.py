# SPDX-License-Identifier: GPL-3.0-or-later
"""CW66 second cycle. Read samples from stdin. No transmitter or labels at runtime."""
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin, replace
import cw59
import cw63
import cw66_build

FILES = cw66_build.INPUTS + ('cw66_reader.py',)


def render(main):
    before, separator, body = main.partition('int main(int argc, char** argv) {')
    check(separator and body.count('    auto print =') == 1, 'main')
    tail = body[body.index('    auto print ='):]
    check(tail.count('truth') == 2 and tail.count('for (unsigned char x : truth)') == 2,
          'label references')
    return before+separator+"""
    if (argc != 3) return 2;
    const int n = std::stoi(argv[1]);
    if (n <= 0 || n > 31232) return 3;
    std::vector<double> audio(n);
    if (std::fread(audio.data(), sizeof(double), n, stdin) != size_t(n)
        || std::fgetc(stdin) != EOF) return 4;
    const std::string truth; // Analysis attaches truth after both arms have exited.
""" + replace(tail, 'std::stoi(argv[5])', 'std::stoi(argv[2])')


def build(out, original, previous, observer, base, shadow, source):
    check(not original.is_relative_to(ROOT) and digest(original/'main.cpp') == cw66_build.SOURCE
          and (original/'pin').read_text() == pin(original, cw66_build.INPUTS)+' '+cw66_build.SOURCE,
          'CW66 source')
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
    main = render((original/'main.cpp').read_text())
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    includes = (previous, observer, base, shadow, source, tree, HERE)
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in includes], out/'main.cpp', '-o', out/'pair'],
                   check=True, timeout=80)
    (out/'pin').write_text(pin(out, FILES)+' '+digest(out/'main.cpp'))


if __name__ == '__main__':
    build(*(Path(x).resolve() for x in sys.argv[1:]))
