# SPDX-License-Identifier: GPL-3.0-or-later
"""CW23. Local copies on an alternate-boundary win. No delivery change."""
from hashlib import sha256
from array import array
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw08
import cw15
import cw18

import cw19
from cw19 import PRIMARY

from cw06 import alternative, trace

FILES = cw19.FILES + ('cw23_views.inc', 'cw23.py')
SEED = 26130104
# CW22 binary64 samples and deterministic stock + global retry + scan traces.
PINS22 = {
    'dual': ('5793922cd8191040e0763a80e7bf743c5a655c0eb24de4f8c6a6e607e7bd7974',
             'f6c766c5a74299b2c18ec2f8fc995289acbaa4143f9ff41817d5ad9cbe8a28f4'),
    'dip': ('d3a77bce5e6139563ddc579b67475b3b67a9d4253791f4c0402bc52d5e132147',
            'e9ba2bb9afba8b3fdf67ef54c6a36e23b19508a508fa556edd3c0ab44449a7a9'),
    'third': ('7663d1f54c33b7963888e311ac27a94f04b36f167879db0fd91e9ffe65460b5a',
              'a536e32c61ceaad488c58f1b60aeaecd86aec18ccd8b7eecbbdaee0bfcf88206'),
    'combined': ('097879f3e8ac094664ec35fea270414971dade9c5232e75cb4b95ea660f19ca3',
                 'b1e5e122c2db7f5a457552dd727bcc34dc2dbd932d1df9a48d8c5e0bc1798679'),
}
BASE = '0a26225947db462b74d4a64471c94181c684b695d38453b4ee34cc9a6145c3f8'


def build(out, driver, observer, source):
    check(not driver.is_relative_to(ROOT) and digest(driver/'main.cpp') == BASE
          and (driver/'pin').read_text() == pin(driver, cw19.FILES), 'driver')
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (observer, source)), 'build')
    for directory, files, hashes in [(source, cw08.FILES, cw15.OBSERVER),
                                     (observer, cw18.FILES, cw19.SHADOW)]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    h = (observer/'m110d/appd_rx.h').read_text()
    anchor = '    bool cw06_retry(const RxResult& stock, Cw06Trial (&arms)[2]) {'
    h = replace(h, anchor, (HERE/'cw23_views.inc').read_text()+anchor)
    h = replace(h, '        probe.cw02_frames = 0;', """        probe.cw02_frames = 0;
        cw23_narrow.clear();
        cw23_wide.clear();""")
    h = replace(h, '                if (cw18_trace)', """                if (cw18_trace && (b+hop-start)%256 == 0)
                    (n == 256 ? cw23_narrow : cw23_wide).push_back(hit ? center : 999);
                if (cw18_trace)""")
    h = replace(h, '        std::fprintf(stderr, "activity ', '        cw23_frames = probe.cw02_frames;\n        std::fprintf(stderr, "activity ')
    (out/'m110d/appd_rx.h').write_text(h)
    main = (driver/'main.cpp').read_text()
    main = replace(main, '    receiver.observe18(stock);', """    receiver.observe18(stock);
    const int word = receiver.cw23_word(stock);
    AppDRx::Cw06Trial test[2];
    const auto original = cw06_words;
    receiver.cw23_views(stock, word, test);
    const auto local = cw06_words;
    cw06_words = original;""")
    tail = main[main.index('    for (const auto& x : cw06_words)'):]
    main = replace(main, tail, tail[:tail.rindex('}')]+"""
    std::printf("local %d\\n", word);
    for (const auto& a : test) print(a.hits, a.windows, a.decoded);
"""+tail.replace('cw06_words', 'local'))
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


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
        if not (.25 <= float(q) < .32 and alt == '1' and weak == '0' and a != b
                and min(int(a), int(b)) >= 0 and int(c) == int.from_bytes(x.got[5*j:5*j+5], 'big')):
            continue
        for start in range(20*j, 20*j+13):
            z = [positions.get(i*256) for i in range(start, start+8)]
            if None not in z and all(abs(u-v) <= 1 for u, v in zip(z, z[1:])):
                return j
    return -1


def roster():
    for m in PRIMARY:
        yield SEED, m


def matched(signals):
    a, b, c, d = (signals[m] for m in PRIMARY)
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in signals.values()), 'samples')
    for v in (b, c, d):
        check(v[:19072] == a[:19072] and v[24192:] == a[24192:], 'outside third word')
    check(a != b and c != a and all(abs((w-y)-(z-x)) < 1.e-12
          for x, y, z, w in zip(a, b, c, d)), 'unpaired stress')


def split(lines):
    i, = [j for j, s in enumerate(lines) if s.startswith('local ')]
    base = lines[:i]
    word = int(lines[i].split()[1])
    arms = [alternative(s) for s in lines[i+1:i+3]]
    local = lines[i+3:]
    check(len(arms) == 2 and [s for s in base[4:] if s.startswith('0 ')] ==
          [s for s in local if s.startswith('0 ')], 'stock stages')
    return base, word, arms, local


def stable(x, arms, j, stages, truth):
    if j < 2 or not x.eom or x.end != 8*len(truth) or len(x.got) != len(truth):
        return False
    for i, y in enumerate(arms, 1):
        if not (y.attempt and y.eom and y.raw == x.raw and y.end == x.end
                and y.got == truth and y.got[:5*j] == x.got[:5*j]
                and y.got[5*j+5:] == x.got[5*j+5:]):
            return False
        errors = [s[-1] for s in stages if s[:2] == (i, j)]
        if errors != [[0, 0, 0]]:
            return False
    return len(arms) == 2


def observe(n, m, lines, records):
    base, word, arms, local = split(lines)
    counts, x = cw19.inspect(n, m, base, records)
    check(word == flag(x, base[4:], records), 'trigger drift')
    check([a[1] for a in arms] == ([0, 0] if word < 0 else [40, 20]), 'view scope')
    if word < 0:
        check(local == [s for s in base[4:] if s.startswith('0 ')], 'unexpected observation')
        return counts, x
    truth = bytes.fromhex(base[0].split()[0])
    views = [a[2] for a in arms]
    stages = trace(local, truth, (x, *views))
    counts['inspected'] = 1
    counts['stable'] = int(stable(x, views, word, stages, truth))
    print('local word', word, [(h, w, y.end, y.got == truth) for h, w, y in arms],
          [s for s in stages if s[1] == word], flush=True)
    return counts, x


def assess(n, m, sha, lines, records):
    base, word, _, _ = split(lines)
    signature = '\n'.join([base[0].split()[0], *base[1:], *records[:-1]])
    check(n == SEED and (sha, sha256(signature.encode()).hexdigest()) == PINS22[m], 'CW22 drift')
    counts, x = observe(n, m, lines, records)
    check(word == -1 or (m == 'combined' and word == 2), 'control activation')
    return counts, x


def collect(out, build, verify):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages, signals, rows = set(), {}, {}, {}
    totals = Counter()
    for n, m in roster():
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
        print(n, m, end=' ', flush=True)
        signal = array('d')
        signal.frombytes((folder/'wave').read_bytes())
        signals[m] = signal
        counts, rows[m] = assess(n, m, sha, lines, records)
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    print(dict(totals), flush=True)
    matched(signals)
    check(totals['records'] == 4 and totals['primary_EE'] == 3 and totals['primary_WW'] == 1
          and cw19.attributed(rows, bytes.fromhex(messages[SEED])), 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return totals['stable'] == totals['inspected'] == 1


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    if len(sys.argv) == 6 and sys.argv[5] == 'build':
        build(dest, *(Path(v).resolve() for v in sys.argv[2:5]))
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        if not collect(dest, Path(sys.argv[2]).resolve(), bool(sys.argv[3:])):
            sys.exit(3)
