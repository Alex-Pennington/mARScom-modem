# SPDX-License-Identifier: GPL-3.0-or-later
"""CW25. Withhold only when two stable views corroborate a discarded rescore."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, check
from cw02 import digest, pin, replace
import cw08
import cw19
import cw23
import cw24
from cw19 import PRIMARY

FILES = cw23.FILES + ('cw24.py', 'cw25_veto.inc', 'cw25.py')
GROUPS = ((26130304,), (26130504, 26130604), (26130704, 26130804))
PINS24 = {
    'dual': ('7edfc66992960d61b77fddbbf0310e53e08e08f49901cf6b5efbe9afe1a308a7',
             'e3dd1b500a6fc987fcd6dff82975ab2edb217028bf681b343483ba498e895a04'),
    'dip': ('91879329e769bc93b989f4d2c8f92cf124ae3905adf824150ac15c51dcd05485',
            '4ecdba0442c35854531796a7ab52a53c3c7c42c70a6654a092af1ca310652c0d'),
    'third': ('698257c2b6285f76908735d6861871b06e23e6ba74c226ee0b66c779bef5da90',
              '2e36f5fe3b3edd3a612c66e2a1e8434ea845731ae4e6e6d7be69e6e140eb87ac'),
}


def build(out, driver, observer, source):
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (driver, observer, source)), 'build')
    for directory, files, hashes in [
            (source, cw08.FILES, cw23.cw15.OBSERVER),
            (observer, cw23.cw18.FILES, cw19.SHADOW),
            (driver, cw23.FILES, {
                'main.cpp': 'cdbb08f29422b3a9e09328c9cdb5200453225ddc6c2978d2fb87b791ec36e6a9',
                'm110d/appd_rx.h': 'a132fe155e126a47e0b6dbdd4f1d68d5507b07336b95079e80c6b36cccc2f9d2'})]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    out.mkdir(mode=0o700)
    main = (driver/'main.cpp').read_text()
    anchor = 'using namespace m110d;'
    main = replace(main, anchor, anchor+'\n#include "cw25_veto.inc"')
    main = replace(main, '    cw06_words = original;', """    auto trial = stock;
    if (cw25_conflict(stock, word, test, local)) {
        trial.eom = false;
        trial.eom_bit = -1;
        trial.bytes.clear();
    }
    cw06_words = original;""")
    main = replace(main, '    print(0, 0, stock);', '    print(0, 0, stock);\n    print(0, 0, trial);')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(driver), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(3), 'group')
    for n in GROUPS[group]:
        modes = (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw') if group else tuple(PINS24)
        for mode in modes:
            yield n, mode


def veto(x, j, arms, local):
    if j < 2:
        return False
    words = [[], [], []]
    for line in local:
        arm, _, _, _, a, b, c = line.split()
        words[int(arm)].append(tuple(map(int, (a, b, c))))
    a, b = (v[2] for v in arms)
    return (cw08.proposal(x, a, b, words) and len(words[0]) > j
            and words[0][j][1] != words[0][j][2]
            and words[0][j][1] == int.from_bytes(a.got[5*j:5*j+5], 'big'))


def assess(n, m, lines, records, sha, selected):
    trial = cw08.c.parse(lines[2])
    original = lines[:2]+lines[3:]
    if selected:
        signature = '\n'.join([original[0].split()[0], *original[1:], *records[:-1]])
        check(n == GROUPS[0][0] and (sha, sha256(signature.encode()).hexdigest()) == PINS24[m],
              'CW24 drift')
    base, j, arms, local = cw23.split(original)
    x = cw08.c.parse(base[1])
    block = veto(x, j, arms, local)
    check(trial == (x._replace(eom=0, end=-1, got=b'') if block else x), 'veto mismatch')
    counts, _ = cw24.inspect(n, m, original, records)
    if m in PRIMARY:
        truth = bytes.fromhex(lines[0].split()[0])
        pair = cw08.c.classify(x, truth)+cw08.c.classify(trial, truth)
        counts['actual_'+pair] = 1
        check(not block or pair == 'WM', 'lost exact or unsafe change')
    else:
        check(not block, 'control veto')
    counts['prevented'] = int(block)
    return counts


def group_run(out, build, group, key, seen, messages, verify):
    totals, signals = Counter(), {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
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
        if group and m in (*PRIMARY, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts = assess(n, m, lines, records, sha, group == 0)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for waves in signals.values():
        cw19.verify_inputs(waves)
    print(group, dict(totals), flush=True)
    check(totals['records'] == (18 if group else 3), 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    if not group:
        check(totals['actual_EE'] == 2 and totals['eligible_wrong'] == 1, 'selected baseline')
    return totals['prevented'] > 0


def collect(out, build, group, verify):
    check(group in range(3), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not group_run(out, build, g, key, seen, messages, verify or g < group):
            print('HOLD: no wrong prevented')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 6 and sys.argv[5] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:5]))
    else:
        check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(dest, Path(sys.argv[2]).resolve(), int(sys.argv[3]), bool(sys.argv[4:])):
            sys.exit(3)
