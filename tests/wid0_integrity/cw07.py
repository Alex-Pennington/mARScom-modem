# SPDX-License-Identifier: GPL-3.0-or-later
"""CW07. Disjoint early/late transfer pairs with a two-word prefix floor."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
import cw06 as d
from cw06 import alternative, trace, compatible
from cw02 import replace, digest, pin
from cw01_stock import HERE, ROOT, check

FILES = d.FILES + ('cw01_stock.py', 'cw07.py')
BASES = (26126100, 26126200)


def build(out):
    def transform(source):
        path = out/'m110d/appd_rx.h'
        anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
        gate = replace((HERE/'cw06_filter.inc').read_text(),
                       'return std::equal(stock.bytes.begin()', 'return common >= 10 && std::equal(stock.bytes.begin()')
        path.write_text(replace(path.read_text(), anchor, anchor+'\n'+gate))
        walsh = (ROOT/'third_party/m110-modem/src/m110d/appd_walsh.h').read_text()
        for anchor, extra in (
            ('inline void decode_walsh(const WalshInput& in, RxResult& r) {',
             (HERE/'cw06_trace.inc').read_text()),
            ('        const bool weak_block = bq < 0.25;',
             '        cw06_words.push_back({cw06_arm, bq, bool(alt_wins), bq < 0.25});'),
            ('        // Use the first codeword as training for the second pass.',
             '        cw06_words.back().first = cw06_pack(v);'),
            ('        // Deep fades can leave a valid Short block boundary',
             '        cw06_words.back().second = cw06_pack(refined);'),
            ('        if (weak_block && v != refined) break;',
             '        cw06_words.back().last = cw06_pack(refined);')):
            walsh = replace(walsh, anchor, extra+'\n'+anchor)
        (out/'m110d/appd_walsh.h').write_text(walsh)
        base, _ = source.split('    const auto prefix = audio.size();')
        base = replace(base, 'mode == "clean" ?', '(mode == "clean" || mode == "cut") ?')
        prev = (HERE/'cw05.inc').read_text()
        gen = prev[prev.index('        if (mode == "null"'):prev.index('    // No exposure')]
        gen = replace(gen, 'seed-26125700', 'seed%100')
        gen = replace(gen, 'mode != "dual"', 'mode != "cut" && mode != "dual"')
        gen = replace(gen, '        FILE* f =', '        if (mode == "cut") audio.resize(8832+3*5120);\n        FILE* f =')
        gen = replace(gen, 'mode == "full" ||', 'mode == "late" || mode == "full" ||')
        gen = replace(gen, '? 1.-w : 1.;', '? 1.-w : mode == "late" ? w : 1.;')
        header = '    if (argc != 5 || order != "01") return 2;\n    {\n'
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        return base+header+gen+printer+(HERE/'cw06_main.inc').read_text()
    c.cw02.build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1), 'group')
    for offset in range(4, 8):
        modes = ('dual', 'early', 'late', 'full')
        if offset == 4:
            modes += ('clean', 'cut')
        modes += ('other', 'othercw') if offset % 2 else ('null', 'nullcw')
        for mode in modes if offset % 2 == 0 else modes[::-1]:
            yield BASES[group]+offset, mode


def audit(n, mode, lines):
    payload, *metadata = lines[0].split()
    truth = bytes.fromhex(payload)
    cpu, extra, rss, peak, use, mask = map(int, metadata)
    check(len(truth) == 15-n%2 and min(cpu, rss) > 0 and extra >= 0 and peak >= rss
          and use in (0, 1) and 0 <= mask < 8, 'receipt')
    base = c.parse(lines[1])
    arms = [alternative(line) for line in lines[2:4]]
    eligible = c.target(base) and base.attempt and not base.eom and len(base.got) >= 10
    check(not mask or eligible, 'unexpected gate')
    for hits, count, x in arms:
        check(bool(count) == (mask.bit_count() >= 2) and (not x.attempt or x.raw == base.raw),
              'unconfirmed retry')
    a, b = [arm[2] for arm in arms]
    check(use == (compatible(base, a, b) and min(len(base.got), len(a.got)) >= 10), 'selection')
    trial = a if use else base
    protected = mode.startswith(('other', 'null')) or mode == 'cut'
    if protected:
        check(not use and not a.attempt and not b.attempt, 'control changed')
        if mode == 'cut':
            check(not base.eom, 'cut end')
        elif mode.startswith('null'):
            check(not base.ok and not base.eom and not base.attempt, 'noise payload')
    pair = 'control' if protected else c.classify(base, truth)+c.classify(trial, truth)
    if mode.startswith('other'):
        exact = (base.ok and (base.wid, base.il, base.k) == (1, 1, 7)
                 and base.got == truth and base.end == 8*len(truth))
        pair = 'MM' if not base.eom else 'EE' if exact else 'WW'
    records = trace(lines[4:], truth, (base, a, b)) if c.target(base) else []
    check(mode != 'clean' or pair == 'EE', 'clean failure')
    counters = Counter(base_ns=cpu, extra_ns=extra, rss=peak, base_rss=rss,
                       records=1, gated=int(mask.bit_count() >= 2), retries=a.attempt+b.attempt,
                       accepted=use, gains=int(pair == 'ME'), new_wrong=int(pair == 'MW'),
                       losses=int(pair in ('EM', 'EW')), valid_noise=int(mode.startswith('null') and base.ok))
    counters[mode+'_'+pair] += 1
    return counters, pair, [(h, k, x.eom) for h, k, x in arms], records


def superposition(waves):
    a, b, c1, d1 = (waves[k] for k in ('dual', 'early', 'late', 'full'))
    check(len(a) == len(b) == len(c1) == len(d1) == 31232, 'wave sizes')
    check(max(abs(p+q-r-s) for p, q, r, s in zip(a, d1, b, c1)) < 1.e-11, 'crossfade')


def gain_seeds(pairs):
    return [n for n, items in pairs.items()
            if items['dual'] == 'EE' and 'ME' in (items['late'], items['full'])]


def group_run(out, key, group, seen, verify):
    total = Counter()
    pairs, signals, payloads = {}, {}, {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                tmp = Path(tmp)
                complete = tmp/'done'
                complete.mkdir()
                wave = complete/'wave'
                proc = subprocess.run([out/'pair', str(n), m, '01', wave], check=True,
                                      capture_output=True, text=True, timeout=20)
                check(not proc.stderr, 'stderr')
                row = [key, n, m, digest(wave), proc.stdout.splitlines()]
                (complete/'row.json').write_text(json.dumps(row))
                os.rename(complete, folder)
        k, seed, mode, sha, lines = json.loads((folder/'row.json').read_text())
        wave = folder/'wave'
        check((k, seed, mode) == (key, n, m) and digest(wave) == sha and sha not in seen, 'identity')
        seen.add(sha)
        if m in ('dual', 'early', 'late', 'full'):
            a = array('d')
            a.frombytes(wave.read_bytes())
            signals.setdefault(n, {})[m] = a
        payload = lines[0].split()[0]
        check(payloads.setdefault(n, payload) == payload, 'unpaired payloads')
        counts, pair, activity, words = audit(n, m, lines)
        pairs.setdefault(n, {})[m] = pair
        for field in ('base_rss', 'rss'):
            total[field] = max(total[field], counts.pop(field))
        total.update(counts)
        print(n, m, pair, activity, words if pair in ('ME', 'WW') else '', flush=True)
        check(not counts['new_wrong'] and not counts['losses'] and
              counts['accepted'] == counts['gains'], 'unsafe change')
    for waves in signals.values():
        superposition(waves)
    check(len(signals) == 4 and total['records'] == 26 and len(set(payloads.values())) == 4, 'coverage')
    gained = gain_seeds(pairs)
    print(group, dict(total), 'matched gain seeds', gained, flush=True)
    return bool(gained)


def collect(out, group, verify):
    check(group in (0, 1), 'group')
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'changed build')
    seen = set()
    for g in range(group+1):
        if not group_run(out, key, g, seen, verify or g < group):
            print('HOLD: insufficient paired gain')
            return False
    return True


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'use external output')
    if sys.argv[2] == 'build':
        check(not dest.exists(), 'fresh directory required')
        build(dest)
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        if not collect(dest, int(sys.argv[2]), bool(sys.argv[3:])):
            sys.exit(3)
