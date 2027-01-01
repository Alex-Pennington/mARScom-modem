# SPDX-License-Identifier: GPL-3.0-or-later
"""CW40. Choose exactly one path from the native end state."""
from array import array
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw28
import cw29
import cw30
import cw32
import cw33
import cw37
import cw38
import cw39

FILES = cw39.FILES + ('cw40.py',)
GROUPS = ((26134504,), (26134904, 26135004), (26135104, 26135204))
SELECTED = {
    'dual': ('e42df68d3e0cdbb5d2ef8bd93f85c1c02acb31e468d1df298da2fbe27a8ca191',
           '522e8b533110cafdbc0b4175fa52cda283cfb19dfafd418b925ca74c8732972d'),
    'dip': ('89534bff14bee644bf5dce1ab8b843691bdb88478caecaf763a9f0149ca4ea77',
           '0d05b64c80d51e5143b94e31d2c2e322629f090e85ce037de92b8c5fae412459'),
    'third': ('06570b609576561ac2238cb46b526754ba6904f0ff6a79338db5ba954d0c9a74',
           '0fae86966c4f65ff609e4a9fe1edd9deec09001735adeb2b16a30082e8414a63'),
    'combined': ('afee4fef0287ca3a06133c88b19ed2cbb90a616f2139325494ac75a72bd08ab8',
           'f31bc41a442c8d9363c0ea03e73dcd425871c4e8ef3a8ec68d615988e691bf5a'),
    'brief': ('bc5c2efb179198ed98839f51ab01dcdf9783cee91082e0e303cf8b5175fedb0a',
           '9dcda5ece34db960dd0d7acfe9ec80e341f7dba5c0fa00a6fb561582bdc3cfed'),
    'briefdip': ('f5fb62bfd12a6ac5c52ad3ebcdd212a8cc6b09ad3152a3b018c148d78a8343e2',
           'ef8731df64602a678af76c67f67045c04dc92387b86819999a722e136495cfd4'),
}


def combine(veto, retry):
    inc = '#include "cw29_veto.inc"'
    prefix = '#include "cw33_prefix.inc"'
    route = '    receiver.observe18(stock);'
    a, b = veto.split(route)
    c, d = retry.split(route)
    check(a == replace(c, prefix, inc), 'different native pass')
    check(b.endswith('}\n') and d.endswith('}\n'), 'main tail')
    return (replace(a, inc, inc+'\n'+prefix) + route +
            '\n    if (stock.eom) {' + b[:-2] + '    } else {' + d[:-2] + '    }\n}\n')


def header(veto, retry):
    anchor = '    bool cw06_retry('
    start = retry.index('    mutable bool cw28_active')
    methods = retry[start:retry.index(anchor)]
    methods = methods.replace('cw28_bins[0]', 'cw23_narrow').replace('cw28_bins[1]', 'cw23_wide')
    check('cw28_bins' not in methods and 'cw21_views(' in methods, 'scan sharing')
    line = '        cw23_frames = probe.cw02_frames;'
    veto = replace(veto, line, line+'''
        cw28_active = (cw23_frames & (cw23_frames-1)) &&
                      windows[0] && windows[1] && 2*hits[0] >= windows[0] && 2*hits[1] >= windows[1];''')
    return replace(veto, anchor, methods+anchor)


def build(out, vmain, rmain, driver, retry, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for directory, files, hashes in [
            (source, cw29.cw08.FILES, cw29.cw23.cw15.OBSERVER),
            (observer, cw29.cw23.cw18.FILES, cw29.cw19.SHADOW),
            (driver, cw29.FILES, {
                'm110d/appd_rx.h': '71e0b6e23f738f2119ece796be1fe8c5519f7c4215a5065010ecb68e4de467c1'}),
            (retry, cw28.FILES, {
                'm110d/appd_rx.h': '5bce7a6a3ad221080b246e13aaa5054b19cf2c233b6e3d0fd3c5cb055b14ab96'}),
            (vmain, cw38.FILES, {'main.cpp': cw39.SOURCE}),
            (rmain, cw37.FILES, {
                'main.cpp': '1805e7490b122966d329d7158f3ad2e09c38ea93ffe057c0c5d24c5efc01291a'})]:
        check(not directory.is_relative_to(ROOT) and (directory/'pin').read_text() == pin(directory, files),
              'source or build drift')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    (out/'main.cpp').write_text(combine((vmain/'main.cpp').read_text(), (rmain/'main.cpp').read_text()))
    rx = 'm110d/appd_rx.h'
    (out/rx).write_text(header((driver/rx).read_text(), (retry/rx).read_text()))
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def signature(lines, records):
    if lines[3].startswith('prefix '):
        native = [s for s in lines[8:] if s.startswith('0 ')]
        data = '\n'.join([lines[0].split()[0], lines[1], *native, *records[:-1]])
        return sha256(data.encode()).hexdigest()
    return cw32.signature(lines, records)


def decision(ended, retry, pair):
    check(ended != retry, 'wrong branch')
    check(pair in (('EE', 'WM') if ended else ('MM', 'ME')), 'unsafe delivery')
    return pair


def score(n, mode, h, lines, records, selected):
    if selected:
        check((h, signature(lines, records)) == SELECTED[mode], 'selected input or trace drift')
    base, trial = map(cw29.cw08.c.parse, lines[1:3])
    retry = lines[3].startswith('prefix ')
    check(bool(base.eom) != retry, 'path')
    if retry:
        t = cw33.score(n, mode, lines, records, h, False)
    else:
        t = cw29.assess(n, cw39.args(mode)[0], lines, records, h, False)
    truth = bytes.fromhex(lines[0].split()[0])
    if mode in cw39.SIGNALS:
        pair = ''.join(cw29.cw08.c.classify(x, truth) for x in (base, trial))
        check(t['actual_'+pair] == 1, 'trial accounting')
        decision(bool(base.eom), retry, pair)
        if pair == 'WM':
            check(not trial.got and trial.end == -1, 'withheld payload')
        print('delivery', pair, flush=True)
    else:
        check(base == trial and not t['filtered'] and not t['inspected'], 'control change')
        pair = 'control'
    return pair, t


def matched(rows, selected=False):
    check(set(rows) == set(cw39.SIGNALS if selected else cw30.MODES), 'coverage')
    if selected:
        check(all(rows[m] == 'EE' for m in ('dual', 'dip', 'third', 'brief'))
              and rows['briefdip'] == 'MM', 'selected controls')
        return rows['combined'] == 'ME'
    return (rows['combined'] in ('ME', 'WM') and
            all(rows[m] == 'EE' for m in ('dual', 'dip', 'third')))


def collect(out, build, group, verify):
    check(group in range(3) and not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        totals = Counter()
        for seed in GROUPS[g]:
            rows, waves = {}, {}
            for mode in (cw30.MODES if g else cw30.MODES[:6]):
                folder = out/f'{seed}-{mode}'
                if not verify and g == group and not folder.exists():
                    cw39.capture(folder, build, key, seed, mode)
                h, lines, records = cw39.receipt(folder, key, seed, mode, seen, messages)
                print(seed, mode, end=' ', flush=True)
                pair, t = score(seed, mode, h, lines, records, not g)
                rows[mode] = pair
                if pair != 'control':
                    totals[('short_' if mode in cw30.SHORT else 'primary_')+pair] += 1
                if g and mode in cw39.SIGNALS + cw39.NOISE:
                    waves[mode] = array('d', (folder/'wave').read_bytes())
                totals['rss'] = max(totals['rss'], t['rss'])
                for name in ('records', 'base_ns', 'scan_ns', 'extra_ns', 'filtered', 'prevented'):
                    totals[name] += t[name]
            if g:
                cw37.verify_inputs(waves)
            totals['matched'] += int(matched(rows, not g))
        print(g, dict(totals), flush=True)
        check(totals['records'] == (24 if g else 6) and
              0 <= 2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns']
              and 0 < totals['rss'] <= 65536, 'coverage or cost')
        if not totals['matched']:
            return False
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                       int(sys.argv[4]), sys.argv[1] == 'verify'):
            sys.exit(3)
