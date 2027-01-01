# SPDX-License-Identifier: GPL-3.0-or-later
"""CW06, test-only local spectral excision and word tracing."""
from collections import Counter
from pathlib import Path
import json
import math
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
from cw02 import replace, digest, pin
from cw01_stock import HERE, ROOT, check

FILES = c.FILES + ('cw06.py', 'cw06_filter.inc', 'cw06_trace.inc', 'cw06_main.inc')
OLD = (26125705, 26125707)
WAVES = {
    (26125705, 'dual'): 'a4ae8a660ae7c10417f7252e57f6ac0bb31b5859ea974715f9aeb6e8322a5b9d',
    (26125705, 'early'): '5b11844336eecdd120fa14af0598a249a557e3ff73990f897fe2c4d3996e853c',
    (26125705, 'full'): '7064984017bbe5010cc94de6828f39269af9886b59d4ca3b2d746914b92d81aa',
    (26125707, 'dual'): '350e9922ed53a0c317ea0fb047b1bf3473bd5e7ff248e3aa28a395b566478033',
    (26125707, 'early'): '5adf8dfbe6e662931aa43d92e9333ef7327f8b70a0265ae319d9b4a8c510986a',
    (26125707, 'full'): 'f45cbac8ac77efcb6e80fc6f70a947156c3482ffa80e4a64ce3faebb6b0e211b',
}


def build(out):
    def transform(source):
        path = out/'m110d/appd_rx.h'
        anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
        path.write_text(replace(path.read_text(), anchor, anchor+'\n'+(HERE/'cw06_filter.inc').read_text()))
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
        header = '    if (argc != 5 || order != "01") return 2;\n    {\n'
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        return base+header+gen+printer+(HERE/'cw06_main.inc').read_text()
    c.cw02.build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1, 2), 'group')
    if not group:
        for seed in OLD:
            for mode in ('dual', 'early', 'full'):
                yield seed, mode
    else:
        for n, mode in c.roster(group):
            yield n+100, mode
            if mode == 'clean':
                yield n+100, 'cut'


def compatible(stock, a, b):
    return bool(a.eom and b.eom and a.got and a.got == b.got and a.end == b.end == 8*len(a.got)
                and stock.got[:len(a.got)] == a.got[:len(stock.got)])


def alternative(line):
    hits, windows, *other = line.split()
    # Payload-only paths share the confirmed stock header. No new acquisition.
    check(other[0] == '0', 'unexpected acquisition')
    other[0] = other[2]
    y = c.parse('0 0 '+' '.join(other))
    hits, windows = int(hits), int(windows)
    check(0 <= hits <= windows and bool(y.attempt) == (windows > 0 and 2*hits >= windows)
          and (not y.attempt or c.target(y)), 'activity gate')
    return hits, windows, y


def trace(lines, truth, arms):
    ref = (truth + bytes.fromhex('4b65a5b2')).ljust(20, b'\0')
    groups = [[], [], []]
    for line in lines:
        arm, q, alt, weak, *words = line.split()
        a, q, alt, weak = int(arm), float(q), int(alt), int(weak)
        values = list(map(int, words))
        check(0 <= a < 3 and math.isfinite(q) and q >= 0 and alt in (0, 1) and weak in (0, 1)
              and (abs(q-.25) < 1.e-11 or bool(weak) == (q < .25)) and len(values) == 3
              and all(-1 <= v < 2**40 for v in values)
              and (all(v >= 0 for v in values) or (weak and values == [-1]*3)), 'trace')
        groups[a].append((q, alt, weak, values))
    records = []
    for idx, (x, group) in enumerate(zip(arms, groups, strict=True)):
        check(len(group) >= x.blocks and (not group or x.attempt), 'trace count')
        body = b''.join(vals[-1].to_bytes(5, 'big') for _, _, _, vals in group[:x.blocks])
        check(body.startswith(x.got) and (not x.eom or
              (x.end == 8*len(x.got) and body[len(x.got):].startswith(bytes.fromhex('4b65a5b2')))),
              'decoded bytes')
        for j, (q, alt, weak, values) in enumerate(group[:4]):
            expected = int.from_bytes(ref[5*j:5*j+5], 'big')
            errors = [(v ^ expected).bit_count() if v >= 0 else None for v in values]
            records.append((idx, j, round(q, 5), alt, weak, errors))
    return records


def audit(n, mode, lines, prior=None):
    payload, *metadata = lines[0].split()
    truth = bytes.fromhex(payload)
    cpu, extra, rss, peak, use, mask = map(int, metadata)
    check(len(truth) == 15-n%2 and min(cpu, rss) > 0 and extra >= 0 and peak >= rss
          and use in (0, 1) and 0 <= mask < 8, 'receipt')
    base = c.parse(lines[1])
    if n in OLD:
        check(prior is not None and prior[0].split()[0] == payload and c.parse(prior[1]) == base,
              'native comparison')
    arms = [alternative(line) for line in lines[2:4]]
    eligible = c.target(base) and base.attempt and not base.eom and len(base.got) >= 10
    check(not mask or eligible, 'unexpected gate')
    for hits, count, x in arms:
        check(bool(count) == (mask.bit_count() >= 2) and (not x.attempt or x.raw == base.raw),
              'unconfirmed retry')
    a, b = [arm[2] for arm in arms]
    check(use == compatible(base, a, b), 'selection')
    trial = a if use else base
    protected = mode.startswith(('other', 'null')) or mode == 'cut'
    if protected:
        check(not use and not a.attempt and not b.attempt, 'control changed')
        if mode == 'cut':
            check(not base.eom, 'cut end')
        elif mode.startswith('null'):
            check(not base.eom and not base.attempt, 'noise payload')
    pair = 'control' if protected else c.classify(base, truth)+c.classify(trial, truth)
    records = trace(lines[4:], truth, (base, a, b)) if c.target(base) else []
    check(mode != 'clean' or pair == 'EE', 'clean failure')
    counters = Counter(base_ns=cpu, extra_ns=extra, rss=peak, base_rss=rss,
                       records=1, gated=int(mask.bit_count() >= 2), retries=a.attempt+b.attempt,
                       accepted=use, gains=int(pair == 'ME'), new_wrong=int(pair == 'MW'),
                       losses=int(pair in ('EM', 'EW')), valid_noise=int(mode.startswith('null') and base.ok))
    counters[mode+'_'+pair] += 1
    return counters, pair, [(h, k, x.eom) for h, k, x in arms], records


def collect(out, old, group, verify=False):
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'build fingerprint')
    seen = set()
    for g in range(group+1):
        total = Counter()
        for seed, mode in roster(g):
            name = f'{seed}-{mode}.json'
            path = out/name
            if not verify and g == group and not path.exists():
                tmp = path.with_suffix('.part')
                with TemporaryDirectory(dir=out) as directory, tmp.open('x') as f:
                    wave = Path(directory)/'samples'
                    lines = subprocess.check_output([out/'pair', str(seed), mode, '01', wave],
                                                    text=True, timeout=20).splitlines()
                    json.dump([key, seed, mode, digest(wave), lines], f)
                tmp.rename(path)
            k, n, label, sha, lines = json.loads(path.read_text())
            check((k, n, label) == (key, seed, mode) and sha not in seen
                  and len(bytes.fromhex(sha)) == 32, 'duplicate or stale')
            seen.add(sha)
            prior = None
            if not g:
                _, num, tag, h, _, prior = json.loads((old/name).read_text())
                check((num, tag, h) == (seed, mode, sha) and h == WAVES[seed, mode], 'waveform')
            counts, pair, hits, words = audit(seed, mode, lines, prior)
            for m in ('rss', 'base_rss'):
                total[m] = max(total[m], counts.pop(m))
            total.update(counts)
            if g == group:
                print(seed, mode, pair, hits, words if not g or pair == 'ME' else '', flush=True)
            check(not counts['new_wrong'] and not counts['losses'], 'unsafe output')
        print(g, dict(total), flush=True)
        if g == 0 and group:
            check(total['gains'] and total['full_ME'] == total['gains'], 'no retained gain')


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'use external output')
    if sys.argv[2] == 'build':
        check(not dest.exists(), 'fresh directory required')
        build(dest)
    else:
        index = int(sys.argv[2])
        check(index in (0, 1, 2), 'group')
        collect(dest, Path(sys.argv[3]).resolve(), index, sys.argv[4:] == ['--verify'])
