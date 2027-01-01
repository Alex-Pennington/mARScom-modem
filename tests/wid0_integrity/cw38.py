# SPDX-License-Identifier: GPL-3.0-or-later
"""CW38. Selected test of a later-word veto on marker-matched exposures."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw30
import cw32
import cw29

FILES = cw32.FILES + ('cw38.py',)
SEED = 26134404
PAIRS = {
    'dual': ('4a8807e988501e52a45444881fadfdf72a5f8b6e0ee04052487c35e82a622c7d',
           '7e6e9282553117cb8233801434adbdb64847e64b3b132b33069632ec8594db0b'),
    'dip': ('4cb7dc13068b1cdfca972e7661af2693c43e484df288cd8e216457847e37659c',
           'c42a8b2b0d74af5a2181decb3c8990cd352529e69009da13f0d664436aac9d3e'),
    'third': ('94a14da101e18dfa25de7ab41ed25a453b190cd9600f2e382390ef47cd508d9a',
           '6aea64f7db7b2d9ced8875a972e99b0342f29f5443133edbece268ab8902f823'),
    'combined': ('529790ee8a6174a0c482e8d1b37fec5894349aabb2e97194ab093b70019ae89d',
           'c10590b5599f97018b43f99261817b7b866a0553e0d47dc3942712470dd836fd'),
    'brief': ('b556cd9ae0315437f85d1b84e8970a86f3f1f845165e2cc1d392494a1fbc5965',
           '3aa1f1be35aaac17950b77eb87d11ec477dff382aeac7667bfbfe8bd60bbe4de'),
    'briefdip': ('a3d1fccc247c6ec7149cc501eb6e7688153e5bb6721c2f9d607ed618cdcba699',
           '4ca07cb5adf039b4c06c2f1ab23c1d587750b5827d43a43569d583112d610ed3'),
}


def build(out, base, driver, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for directory, files, hashes in [
            (source, cw29.cw08.FILES, cw29.cw23.cw15.OBSERVER),
            (observer, cw29.cw23.cw18.FILES, cw29.cw19.SHADOW),
            (driver, cw29.FILES, {
                'm110d/appd_rx.h': '71e0b6e23f738f2119ece796be1fe8c5519f7c4215a5065010ecb68e4de467c1'}),
            (base, cw32.FILES, {
                'main.cpp': '08b5b7fb69583bfe9375b0e8d08306774aa5d12340cd58c876c056d6859cb0b9'})]:
        check(not directory.is_relative_to(ROOT) and (directory/'pin').read_text() == pin(directory, files),
              'source or build drift')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    main = (base/'main.cpp').read_text()
    main = replace(main, 'const double t = 19072.+i;', 'const double t = 24192.-span+i;')
    main = replace(main, 'audio[19072+i] += x;', 'audio[24192-span+i] += x;')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def passed(t):
    check(t['records'] == 6 and t['primary_EE'] == 4 and t['short_EE'] == 1 and
          t['short_WM'] + t['short_WW'] == 1, 'selected pairs')
    check(t['base_ns'] > 0 and 0 <= 2*(t['scan_ns']+t['extra_ns']) <= t['base_ns']
          and 0 < t['rss'] <= 65536, 'cost')
    return t['short_WM'] == 1


def run(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    totals = Counter()
    for m in PAIRS:
        folder = out/m
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(SEED), cw30.SHORT.get(m, m),
                                       '01' if m in cw30.SHORT else '10', wave], text=True,
                                      capture_output=True, timeout=18, check=True)
                row = [key, SEED, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, mode, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, mode) == (key, SEED, m) and digest(folder/'wave') == sha
              and (sha, cw32.signature(lines, records)) == PAIRS[m], 'selected drift')
        print(SEED, m, end=' ', flush=True)
        t = cw32.score(SEED, m, lines, records, sha, False)
        if m == 'briefdip':
            check(t['short_WM']+t['short_WW'] == 1, 'selected wrong')
        else:
            check(t['short_EE']+t['primary_EE'] == 1, 'exact preservation')
        totals['rss'] = max(totals['rss'], t.pop('rss'))
        totals.update(t)
    print(dict(totals), flush=True)
    return passed(totals)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'arguments')
        if not run(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1] == 'verify'):
            sys.exit(3)
