# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only comparison at native WID 0 EOM. No decoder output changes."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
import cw07
from cw06 import alternative, trace
from cw02 import replace, digest, pin
from cw01_stock import HERE, ROOT, check

FILES = cw07.FILES + ('cw08.py',)
OLD = 26126104
WAVES = {
    'dual': '6b4bf25ab3f8cb6c26a6f1b53814e653b003749526c19b9a98282d0fbc604de1',
    'early': '9880451cca700729588eff3665f1dc791ae0869434f6c26eac8d6ccef74e5c8f',
    'late': 'a510f0ba0c77d49d0066bdd10ae58b46fb4a8cf36e4b548948dd18849ed07893',
    'full': '840530f1cabb4ac05521c150946a01f9d4929a5607f78cfabd9b38cb2bc98df7',
}


def build(out):
    def transform(source):
        path = out/'m110d/appd_rx.h'
        anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
        # Run a shadow diagnostic only. Keep actual stock delivery unchanged.
        gate = replace((HERE/'cw06_filter.inc').read_text(), 'stock.eom ||',
                       '!stock.eom || stock.eom_bit != 8*long(stock.bytes.size()) ||')
        gate = replace(gate, 'stock.bytes.size() < 10', 'stock.bytes.size() < 15')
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
        main = replace((HERE/'cw06_main.inc').read_text(),
                       'const bool use = receiver.cw06_retry(stock, arms);',
                       '(void)receiver.cw06_retry(stock, arms); const bool use = false;')
        return base+header+gen+printer+main
    c.cw02.build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1, 2), 'group')
    if group == 0:
        for mode in WAVES:
            yield OLD, mode
    else:
        for n, mode in cw07.roster(group-1):
            yield n+200, mode


def proposal(stock, a, b, words):
    # Pure observation. No transmitted length, seed, mode or truth is available.
    if not (c.target(stock) and stock.eom and len(stock.got) >= 15
            and a.attempt and b.attempt and a.eom and b.eom
            and a.end == b.end == stock.end == 8*len(stock.got)
            and a.got == b.got and len(a.got) == len(stock.got)
            and a.got[:10] == stock.got[:10]):
        return False
    diff = {i//5 for i, (x, y) in enumerate(zip(stock.got, a.got, strict=True)) if x != y}
    if len(diff) != 1:
        return False
    j = diff.pop()
    if (j+1)*5 > len(stock.got):
        return False
    vals = []
    for arm in range(3):
        if len(words[arm]) <= j:
            return False
        v = words[arm][j]
        payload = (stock, a, b)[arm].got[5*j:5*j+5]
        if len(v) != 3 or min(v) < 0 or v[-1] != int.from_bytes(payload, 'big'):
            return False
        vals.append(v)
    return vals[0][0] != vals[0][1] and all(len(set(v)) == 1 for v in vals[1:])


def audit(n, mode, lines):
    payload, *metadata = lines[0].split()
    cpu, extra, rss, peak, use, mask = map(int, metadata)
    check(min(cpu, rss) > 0 and extra >= 0 and peak >= rss and use == 0 and 0 <= mask < 8, 'receipt')
    base = c.parse(lines[1])
    arms = [alternative(line) for line in lines[2:4]]
    eligible = (c.target(base) and base.attempt and base.eom and base.end == 8*len(base.got)
                and len(base.got) >= 15)
    check(not mask or eligible, 'unexpected gate')
    for hits, count, x in arms:
        check(bool(count) == (mask.bit_count() >= 2) and (not x.attempt or x.raw == base.raw),
              'unconfirmed retry')
    a, b = [arm[2] for arm in arms]
    words = [[], [], []]
    for line in lines[4:]:
        fields = line.split()
        check(len(fields) == 7 and fields[0] in ('0', '1', '2'), 'stages')
        words[int(fields[0])].append(tuple(map(int, fields[-3:])))
    choose = proposal(base, a, b, words)
    # Only now consult the known message.
    truth = bytes.fromhex(payload)
    check(len(truth) == 15-n%2, 'fixture')
    records = trace(lines[4:], truth, (base, a, b)) if c.target(base) else []
    if mode.startswith(('other', 'null')) or mode == 'cut':
        check(not choose and not a.attempt and not b.attempt, 'control')
        if mode.startswith('other'):
            exact = (base.ok and (base.wid, base.il, base.k) == (1, 1, 7) and
                     base.got == truth and base.end == 8*len(truth))
            pair = 'MM' if not base.eom else 'EE' if exact else 'WW'
        else:
            check(not base.eom and (mode == 'cut' or not (base.ok or base.attempt)), 'noise or cut')
            pair = 'control'
    else:
        pair = c.classify(base, truth)+c.classify(a if choose else base, truth)
        check(mode != 'clean' or pair == 'EE', 'clean failure')
    counts = Counter(base_ns=cpu, extra_ns=extra, base_rss=rss, rss=peak, records=1,
                     confirmed=int(mask.bit_count() >= 2), retries=a.attempt+b.attempt,
                     paired_ends=int(a.eom and b.eom and a.end == b.end == base.end),
                     proposed=int(choose), corrected=int(pair == 'WE'),
                     new_wrong=int(choose and pair != 'WE'), losses=int(pair == 'EW'))
    counts[mode+'_'+pair] += 1
    return counts, pair, [(h, k, x.eom) for h, k, x in arms], records


def group_run(old, out, key, group, seen, verify):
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
        if not group:
            _, prev, tag, h, native = json.loads((old/f'{n}-{m}'/'row.json').read_text())
            check((prev, tag, h) == (n, m, sha) and sha == WAVES[m]
                  and native[0].split()[0] == lines[0].split()[0]
                  and native[1] == lines[1] and native[4:] == lines[4:4+len(native[4:])], 'prior')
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
        print(n, m, pair, activity, words if pair in ('WE', 'WW') else '', flush=True)
        check(not counts['new_wrong'] and not counts['losses'] and
              counts['proposed'] == counts['corrected'], 'unsafe change')
    for waves in signals.values():
        cw07.superposition(waves)
    if group == 0:
        check(total['records'] == 4 and pairs[OLD]['dual'] == pairs[OLD]['early'] == 'EE'
              and all(pairs[OLD][m].startswith('W') for m in ('late', 'full')), 'retained')
        print(group, dict(total), flush=True)
        return bool(total['corrected'])
    check(len(signals) == 4 and total['records'] == 26 and len(set(payloads.values())) == 4, 'coverage')
    gained = [s for s, items in pairs.items()
              if items['dual'] == 'EE' and 'WE' in (items['late'], items['full'])]
    print(group, dict(total), 'matched gain seeds', gained, flush=True)
    return bool(gained)


def collect(old, out, group, verify):
    check(group in (0, 1, 2), 'group')
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'changed build')
    seen = set()
    for g in range(group+1):
        if not group_run(old, out, key, g, seen, verify or g < group):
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
        check(sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(Path(sys.argv[3]), dest, int(sys.argv[2]), bool(sys.argv[4:])):
            sys.exit(3)
