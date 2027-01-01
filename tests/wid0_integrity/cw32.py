# SPDX-License-Identifier: GPL-3.0-or-later
"""CW32. Frozen CW29 whole-message veto on paired CW30 durations."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin
import cw29
import cw30
from cw30 import MODES, PRIMARY, SHORT

FILES = tuple(dict.fromkeys(cw29.FILES + cw30.FILES + ('cw32.py',)))
GROUPS = ((26132204,), (26132504, 26132604), (26132704, 26132804))
# Hash of PCM and signature of truth, native output, native stages and scan bins.
PINS30 = {
    'dual': ('caa118e0d64f7ac973b57955652d82787342afb3e2390312aecadf227eb05a94',
              'dbfcce765bc928dbb8226e6e3458f923f9cb3717c5952d5445d0a33e1c168902'),
    'dip': ('4d5a38758b02b3f1bbbfb44460e40d61ee57552990089e32601c5775b5192329',
             '857d318392e281a8a0b36c6fe9c1af7b6c18a6abf07ea599af6fc6cac48bbe92'),
    'third': ('8946cbbde5805c8a4e3d2f1f51dcb108ea179b45f04f124df681a2229e00313d',
               '48932e370dc4bde051af0231ddfe8a742a6e27d23b4e9a476b06fec5f868811e'),
    'combined': ('7636bb5c2a82f4248df46f87819edd27d84d63c2f79dcab3249738c577f1bd65',
                  '6c238059cd198af93e8f99dca4547b06ddb4226615cf0608b12a18606af8a9c5'),
    'brief': ('9ee3bc23eeee94ac0de6961950ea5f6a9057288012a343ac2cb5ec27f5fe29e8',
               '3b938e98c12ab896189f087a5df203b06a153b49168635e67217222df3166b4f'),
    'briefdip': ('124ac5ae26a8dbccc77e1e3f99134a61230ae5bbb279795d443861c91b136fbb',
                  'f20b381b51ed859dba3451f96813d58cdc4cfb23152a08b1193bc21035dddf84'),
}


def build(out, driver, channel, observer, source):
    check(not out.exists(), 'fresh build required')
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    for directory, files, hashes in [
            (source, cw29.cw08.FILES, cw29.cw23.cw15.OBSERVER),
            (observer, cw29.cw23.cw18.FILES, cw29.cw19.SHADOW),
            (driver, cw29.FILES, {
                'main.cpp': '27fc280b69adca50456f2e0f66c4aa99df75ca685696ba0379174033deaf9434',
                'm110d/appd_rx.h': '71e0b6e23f738f2119ece796be1fe8c5519f7c4215a5065010ecb68e4de467c1'}),
            (channel, cw30.FILES, {
                'main.cpp': '3058352d1db0147c2bbd5b2950bbb1028fb47caf429eb7aaccbdeae86a700e8a'})]:
        check(not directory.is_relative_to(ROOT) and (directory/'pin').read_text() == pin(directory, files),
              'source or build drift')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    out.mkdir(mode=0o700)
    # Transplant only the generator, keeping receiver and all decisions from CW29.
    start, end = 'int main(int argc, char** argv)', '    auto print ='
    main = (driver/'main.cpp').read_text()
    generator = (channel/'main.cpp').read_text()
    block = generator[generator.index(start):generator.index(end)]
    (out/'main.cpp').write_text(main[:main.index(start)] + block + main[main.index(end):])
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(len(GROUPS)), 'group')
    return [(n, m) for n in GROUPS[group] for m in (MODES if group else MODES[:6])]


def signature(lines, records):
    base = lines[:lines.index(next(s for s in lines if s.startswith('local ')))]
    native = [s for s in base[5:] if s.startswith('0 ')]
    data = '\n'.join([base[0].split()[0], base[1], *native, *records[:-1]])
    return sha256(data.encode()).hexdigest()


def passed(t, group):
    n = 2 if group else 1
    check(t['records'] == (24 if group else 6), 'coverage')
    for name, size in [('primary', 4), ('short', 2)]:
        check(sum(t[name+'_'+p] for p in ('EE', 'WW', 'WM', 'MM')) == size*n, 'denominator')
    check(t['base_ns'] > 0 and 0 <= 2*(t['scan_ns']+t['extra_ns']) <= t['base_ns']
          and 0 < t['rss'] <= 65536, 'cost')
    if not group:
        check(t['primary_EE'] == 3 and t['short_EE'] == 1 and t['selected_wrong'] == 2,
              'selected baseline')
        return t['primary_WM'] == t['short_WM'] == 1
    return t['primary_WM'] > 0


def score(n, m, lines, records, sha, selected):
    if selected:
        check((sha, signature(lines, records)) == PINS30[m], 'CW30 drift')
    # Pin selection is handled above. Do not use the unrelated CW28 selection.
    counts = cw29.assess(n, SHORT.get(m, m), lines, records, sha, False)
    out = Counter({k: counts[k] for k in ('records', 'base_ns', 'scan_ns', 'extra_ns', 'rss', 'inspected')})
    if m in MODES[:6]:
        pair, = [k[7:] for k, v in counts.items() if k.startswith('actual_') and v]
        out[('short_' if m in SHORT else 'primary_')+pair] += 1
        if selected and m in ('combined', 'briefdip'):
            check(pair in ('WM', 'WW'), 'selected wrong')
            out['selected_wrong'] = 1
        print('delivery', pair, flush=True)
    return out


def group_run(out, build, group, key, seen, messages, verify):
    totals, signals = Counter(), {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), SHORT.get(m, m),
                                       '01' if m in SHORT else '10', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if group and m in (*PRIMARY, *SHORT, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts = score(n, m, lines, records, sha, not group)
        totals['rss'] = max(totals['rss'], counts.pop('rss'))
        totals.update(counts)
    for waves in signals.values():
        cw30.verify_inputs(waves)
    print(group, dict(totals), flush=True)
    return passed(totals, group)


def collect(out, build, group, verify):
    check(group in range(len(GROUPS)), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not group_run(out, build, g, key, seen, messages, verify or g < group):
            print('HOLD: insufficient prevention')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 7 and sys.argv[6] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:6]))
    else:
        check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(dest, Path(sys.argv[2]).resolve(), int(sys.argv[3]), bool(sys.argv[4:])):
            sys.exit(3)
