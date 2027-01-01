# SPDX-License-Identifier: GPL-3.0-or-later
"""CW29. Detect local conflicts independently of the native list recovery cutoff."""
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
from cw06 import trace
import math
from cw19 import PRIMARY

FILES = cw23.FILES + ('cw29_veto.inc', 'cw29.py')
GROUPS = ((26131304, 26131404), (26131704, 26131804), (26131904, 26132004))
PINS28 = {
    (26131404, 'dual'): ('725060dcde3aa5885c3c5329a986df82951fedd95cd82445d7d53aa0c3478e82',
                          '38be9246d5a466a624fb1e482a7adf0fad43eb853a0c7d73fef190a4b57d8b69'),
    (26131404, 'dip'): ('475324737576858b94cc83bdafd541dd8a7aae4f0535e26a00acfc58ac39cdd6',
                          '28296a53dd6bf9b08c3d6357ec4d32c195a50622e14526fede4a50dbbbe18a6c'),
    (26131304, 'third'): ('4a6b2aa7d1635d732ec5c26bc3db7716103b317f2e4533b963e2895ae883da2c',
                          'e676bd1f93942f5617d0f4ac01480583c1678adda00a744c75b51815c755aa78'),
    (26131304, 'combined'): ('122534a318e75cb3b6c32ca4347cdf00768d2f1345eba191ef3afeb9484c9754',
                          'c2be0427545e6bc1563ea70ccfcb9c40841a0b5686e55b942f177e4d6d11613a'),
    (26131404, 'third'): ('27569807d9131a9173c326f2b7b627c15479e505ee90f598a8a09191bf35388a',
                          '5a9ecbadd344628f71d737606ad433b782e2d25b2461cb9c12c06fd4985112ef'),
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
    (out/'m110d').mkdir()
    header = (driver/'m110d/appd_rx.h').read_text()
    header = replace(header, '!(w.quality >= .25 && w.quality < .32)', '!(w.quality >= .25)')
    (out/'m110d/appd_rx.h').write_text(header)
    # Channel only. Neither the exposure nor the group reaches the veto.
    main = replace(main, 'order != "01" && order != "10" && order != "-"',
                   'order != "01" && order != "04"')
    main = replace(main, 'argc != 5 || order != "01"', 'argc != 5 || (order != "01" && order != "04")')
    main = replace(main, 'std::pow(10., -.4)', 'std::pow(10., order == "04" ? -.2 : -.4)')
    anchor = 'using namespace m110d;'
    main = replace(main, anchor, anchor+'\n#include "cw29_veto.inc"')
    main = replace(main, '    cw06_words = original;', """    auto trial = stock;
    if (cw29_conflict(stock, word, test, local)) {
        trial.eom = false;
        trial.eom_bit = -1;
        trial.bytes.clear();
    }
    cw06_words = original;""")
    main = replace(main, '    print(0, 0, stock);', '    print(0, 0, stock);\n    print(0, 0, trial);')
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in range(3), 'group')
    if not group:
        yield from PINS28
        return
    for n in GROUPS[group]:
        for m in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, m


def flag(x, stages, trace):
    # Independent Python check of the C++ trial. No truth or exposure label.
    mask = int(trace[-2].split()[1])
    if not (cw08.c.target(x) and x.raw == 17 and x.attempt and x.eom
            and x.end == 8*len(x.got) and len(x.got) >= 15 and mask.bit_count() >= 2):
        return -1
    active = {}
    for v in trace[:-2]:
        n, t, center, hit = map(int, v.split())
        if hit:
            active[n, t] = center
    positions = {t: z for (n, t), z in active.items() if n == 512 and
                 (256, t) in active and abs(2*active[256, t]-z) <= 2}
    stock = [line.split() for line in stages if line.startswith('0 ')]
    for j in range(2, len(x.got)//5):
        _, q, alt, weak, a, b, c = stock[j]
        if not (.25 <= float(q) and alt == '1' and weak == '0' and a != b
                and min(int(a), int(b)) >= 0 and int(c) == int.from_bytes(x.got[5*j:5*j+5], 'big')):
            continue
        for start in range(20*j, 20*j+13):
            z = [positions.get(i*256) for i in range(start, start+8)]
            if None not in z and all(abs(u-v) <= 1 for u, v in zip(z, z[1:])):
                return j
    return -1


def verify_inputs(waves):
    a, b, c, d, z, t = (waves[m] for m in (*PRIMARY, 'null', 'nullcw'))
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in waves.values()), 'samples')
    lo, hi = 19072, 24192
    for v in (b, c, d):
        check(v[:lo] == a[:lo] and v[hi:] == a[hi:], 'outside third word')
    check(z[:lo] == t[:lo] and z[hi:] == t[hi:], 'noise')
    check(a != b and c != a and t != z, 'missing stress')
    for i in range(lo, hi):
        edge = min(1., (i-lo)/96., (hi-1-i)/96.)
        expected = (10**(-.2)-1)*edge*(a[i]-z[i])
        check(abs(b[i]-a[i]-expected) < 1.e-12, 'signal dip')
        check(abs((c[i]-a[i])-(t[i]-z[i])) < 1.e-12 and
              abs((d[i]-b[i])-(c[i]-a[i])) < 1.e-12, 'interference')


def veto(x, j, arms, local):
    if j < 2:
        return False
    words = [[], [], []]
    for line in local:
        arm, _, _, _, a, b, c = line.split()
        words[int(arm)].append(tuple(map(int, (a, b, c))))
    a, b = (v[2] for v in arms)
    return (cw08.proposal(x, a, b, words) and len(words[0]) > j
            and a.got[5*j:5*j+5] != x.got[5*j:5*j+5])


def assess(n, m, lines, records, sha, selected):
    trial = cw08.c.parse(lines[2])
    base, j, arms, local = cw23.split(lines[:2]+lines[3:])
    if selected:
        signature = '\n'.join([base[0].split()[0], *base[1:], *records[:-1]])
        check((sha, sha256(signature.encode()).hexdigest()) == PINS28[n, m], 'CW28 drift')
    x = cw08.c.parse(base[1])
    check(flag(x, base[4:], records) == j, 'trigger drift')
    check([a[1] for a in arms] == ([0, 0] if j < 0 else [40, 20]), 'view scope')
    block = veto(x, j, arms, local)
    check(trial == (x._replace(eom=0, end=-1, got=b'') if block else x), 'trial drift')
    counts, _ = cw19.inspect(n, m, base, records)
    truth = bytes.fromhex(base[0].split()[0])
    if j >= 0:
        check(m in ('dip', 'third', 'combined'), 'control activation')
        views = [v[2] for v in arms]
        stages = trace(local, truth, (x, *views))
        print('views', [(h, w, y.end) for h, w, y in arms],
              [s for s in stages if s[1] == j], 'withheld', block, flush=True)
        check(all(not v.eom or (v.raw == x.raw and cw08.c.classify(v, truth) == 'E')
                  for v in views), 'unsafe observation')
        counts['inspected'] = 1
    if m in PRIMARY:
        pair = cw08.c.classify(x, truth)+cw08.c.classify(trial, truth)
        counts['actual_'+pair] = 1
        check(not block or pair == 'WM', 'lost exact or unsafe change')
    else:
        check(not block, 'control veto')
    counts['prevented'] = int(block)
    return counts


def valid_pin(actual, current, selected):
    if actual == current:
        return True
    # The first freeze admitted order 01 only. Never accept those pins on fresh cases.
    prior = current.split()
    prior[0] = '5c7e8af536d0d51ffa180f6df1d30c57d29913da1929ac132c82f1641da7c437'
    prior[-1] = 'daaa3bafef90010ba5b2ca48f58e4b0946583452c7ffd1a5394e9565b7519f4a'
    return selected and actual == ' '.join(prior)


def group_run(out, build, group, key, seen, messages, verify):
    totals, signals = Counter(), {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '04' if group else '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines, records = json.loads((folder/'row.json').read_text())
        check(valid_pin(k, key, group == 0) and (seed, exposure) == (n, m) and sha not in seen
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
        verify_inputs(waves)
    print(group, dict(totals), flush=True)
    check(totals['records'] == (18 if group else 5), 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    if not group:
        check(totals['actual_EE'] == 4 and totals['eligible_wrong'] == 1, 'selected baseline')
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
