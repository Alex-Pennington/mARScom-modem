# SPDX-License-Identifier: GPL-3.0-or-later
"""CW10: paired full-file spectral views when stock never acquired."""
from array import array
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw05 as c
from cw01_stock import HERE, ROOT, check
from cw02 import build, digest, pin, replace
from cw07 import superposition

FILES = c.FILES + ('cw01_stock.py', 'cw07.py', 'id05_main.inc', 'cw06_filter.inc',
                   'cw10_main.inc', 'cw10.py')
OLD = 26126904
HASHES = {
    'dual': 'cff7c1f601b40a2a0b27dfa5d83ace81538fabc2c1d191dc55feab15bc5f2514',
    'early': 'cadda41c9efed75e5d406285ae7aea6c7f6aa27a5f289f252c331d064c5fa2dd',
    'late': 'cd750889b2f4f7e9c797495a0f9a58593cc4947e95e31bdfbf09de9bd875a4a0',
    'full': '4991339373e28ba65cf4e4915f8de39fe085259fa8d48fface9be5fe31df120e',
}


def compile_test(out):
    def transform(source):
        path = out/'m110d/appd_rx.h'
        anchor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
        filt = (HERE/'cw06_filter.inc').read_text().split('    struct Cw06Trial')[0]
        rx = replace(path.read_text(), anchor, anchor+'\n'+filt+'''
    int cw10_width = 0, cw10_hits = 0, cw10_windows = 0;''')
        acq = '        if (!acquire_and_read(r)) return r;'
        path.write_text(replace(rx, acq, '''        if (cw10_width) {
            cw10_hits = cw06_filter(y_, 0, cw10_width, cw10_windows);
            if (!cw10_windows || 2*cw10_hits < cw10_windows) return r;
        }
'''+acq))
        base, _ = source.split('    const auto prefix = audio.size();')
        base = replace(base, 'burst(const std::string& payload, int wid) {',
                       'burst(const std::string& payload, int wid, int kLongInterleaver, int kPreambleFrames) {')
        base = replace(base, 'burst(truth, mode == "other" || mode == "othercw")',
                       'burst(truth, int(mode.substr(0,2) == "us"), '
                       'mode.substr(0,2) == "us" ? 0 : 1, mode == "one" ? 1 : 3)')
        base = replace(base, 'mode == "clean" ? tx', 'mode == "cut" ? tx')
        prev = (HERE/'cw05.inc').read_text()
        printer = prev[prev.index('    auto print ='):prev.index('    print(0, 0, base);')]
        gen = (HERE/'id05_main.inc').read_text().split('    for (char arm : order)')[0]
        gen = replace(gen, 'mode == "full" ||', 'mode == "uscw" || mode == "full" ||')
        base = replace(base, 'mode == "cut" ? tx', '(extend || mode == "cut") ? tx')
        gen = replace(gen, '    FILE* f =', '''    } else {
        FILE* prior = std::fopen(argv[5], "rb");
        if (!prior || std::fread(audio.data(), sizeof(double), audio.size(), prior) != audio.size()
            || std::fgetc(prior) != EOF || std::ferror(prior) || std::fclose(prior)) return 6;
    }
    FILE* f =''')
        return base+printer+'    if (!extend) {\n'+gen+(HERE/'cw10_main.inc').read_text()
    build(out, transform=transform, sources=FILES)


def roster(group):
    check(group in (0, 1, 2), 'group')
    if group == 0:
        for m in HASHES:
            yield OLD, m
    else:
        for seed in (OLD+200*group, OLD+200*group+100):
            for m in (*HASHES, 'one', 'us', 'uscw', 'cut', 'null', 'nullcw'):
                yield seed, m


def view(line, tried):
    h, w, rest = line.split(maxsplit=2)
    h, w, r = int(h), int(w), c.parse(rest)
    check(0 <= h <= w and (w > 0) == tried and not r.shift and 0 <= r.mask < 8, 'activity')
    check(not r.acq or (w and 2*h >= w), 'weak activity')
    check(not r.mask or (c.target(r) and r.raw == 17 and r.shape == 'nine-fixed'), 'ID')
    check(r.attempt == (r.mask.bit_count() >= 2), 'confirmation')
    return r


def select(a, b):
    return bool(a.attempt and b.attempt and a.eom and b.eom and a.got and a.got == b.got
                and a.end == b.end == 8*len(a.got) and min(a.data, b.data) >= 0
                and abs(a.data-b.data) <= 24)


def outcome(mode, truth, x):
    if not x.eom:
        return 'M'
    target = (1, 0) if mode.startswith('us') else (0, 1)
    return 'E' if (x.ok and x.k == 7 and (x.wid, x.il) == target
                   and x.got == truth and x.end == 8*len(truth)) else 'W'


def audit(mode, truth, lines):
    info, stock, left, right, final = lines
    ns, extra, rss, tried, used = map(int, info.split())
    x, y = c.parse(stock), c.parse(final)
    check(ns > 0 and extra >= 0 and rss > 0 and not (x.mask or x.shift)
          and tried == (not x.acq and not x.ok and not x.attempt and not x.eom
                        and not x.got and not x.blocks), 'scope')
    a, b = view(left, tried), view(right, tried)
    check(used == select(a, b) and y == (a._replace(mask=0) if used else x), 'selection')
    if mode not in HASHES:
        check(not (a.attempt or b.attempt or used), 'control retry')
    if mode.startswith('null'):
        check(not any(v.ok or v.attempt or v.eom for v in (x, a, b)), 'noise')
        pair = 'noise'
    elif mode == 'cut':
        check(not x.eom, 'cut completion')
        pair = 'cut'
    else:
        pair = outcome(mode, truth, x)+outcome(mode, truth, y)
        check(pair in ('EE', 'WW', 'MM', 'ME') and used == (pair == 'ME'), 'unsafe delivery')
        check(mode not in ('dual', 'one', 'us') or pair == 'EE', 'ordinary positive')
    return pair, ns, extra, rss, tried, used, (a.mask, b.mask)


def run_group(out, old, group, key, verify, seen):
    totals, signals, payloads, pairs = Counter(), {}, {}, {}
    for n, mode in roster(group):
        folder = out/f'{n}-{mode}'
        if not group:
            prior = old/f'{n}-{mode}'
            _, z, exposure, order, saved, records = json.loads((prior/'row.json').read_text())
            check((z, exposure, saved) == (n, mode, HASHES[mode]) and
                  digest(prior/'wave') == saved, 'ID05 wave')
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                args = [out/'pair', str(n), mode, '01', wave]
                if not group:
                    args.append(prior/'wave')
                p = subprocess.run(args, capture_output=True, text=True, timeout=24, check=True)
                check(not p.stderr, 'stderr')
                row = [key, n, mode, digest(wave), p.stdout.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines = json.loads((folder/'row.json').read_text())
        path = folder/'wave'
        check((k, seed, exposure) == (key, n, mode) and sha not in seen and digest(path) == sha, 'identity')
        seen.add(sha)
        if not group:
            check(sha == saved and lines[0] == records[0] and
                  lines[2].split() == records[1+order.index('0')].split()[7:], 'stock drift')
        msg, size = lines[0].split()
        truth = bytes.fromhex(msg)
        check(path.stat().st_size == 8*int(size) and len(truth) == 15
              and payloads.setdefault(n, truth) == truth, 'inputs')
        if mode in HASHES:
            wave = array('d')
            wave.frombytes(path.read_bytes())
            signals.setdefault(n, {})[mode] = wave
        pair, ns, extra, rss, tried, used, masks = audit(mode, truth, lines[1:])
        print(n, mode, pair, tried, used, masks, flush=True)
        pairs.setdefault(n, {})[mode] = pair
        totals['pairs'] += 1
        totals['stock_ns'] += ns
        totals['extra_ns'] += extra
        totals['rss_kib'] = max(totals['rss_kib'], rss)
        totals['retry'] += tried
        totals['used'] += used
        totals[('primary_' if mode in HASHES else 'control_')+pair] += 1
    for waves in signals.values():
        superposition(waves)
    check(len(set(payloads.values())) == len(signals) == (2 if group else 1)
          and totals['pairs'] == (20 if group else 4), 'coverage')
    gained = [n for n, p in pairs.items() if p['dual'] == 'EE' and p['full'] == 'ME']
    print(group, dict(totals), gained, flush=True)
    if group:
        check(totals['extra_ns'] <= totals['stock_ns'] and totals['rss_kib'] <= 65536, 'cost')
    return bool(gained)


def collect(out, old, group, verify):
    check(group in (0, 1, 2), 'group')
    key = pin(out, FILES)
    check((out/'pin').read_text() == key, 'build changed')
    seen = set()
    for g in range(group+1):
        if not run_group(out, old, g, key, verify or g < group, seen):
            print('HOLD: no matched full gain')
            return False
    return True


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    check(not out.is_relative_to(ROOT), 'external output')
    if sys.argv[2] == 'build':
        check(not out.exists(), 'fresh directory required')
        compile_test(out)
    else:
        check(sys.argv[4:] in ([], ['--verify']), 'arguments')
        if not collect(out, Path(sys.argv[3]), int(sys.argv[2]), bool(sys.argv[4:])):
            sys.exit(3)
