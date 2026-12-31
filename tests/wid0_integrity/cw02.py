# SPDX-License-Identifier: GPL-3.0-or-later
"""CW02 paired receiver pilot, outside-Git atomic receipts and offline scoring."""
from collections import Counter
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from cw01_stock import HERE, ROOT, PINS, check

BASES = (26124800, 26124900)
SOURCES = ('cw01.h', 'cw01_stock.cpp', 'cw02_gate.inc', 'cw02_pair.inc')


def replace(s, a, b):
    check(s.count(a) == 1, 'source anchor '+a)
    return s.replace(a, b)


def build(out, *, transform=None, sources=SOURCES):
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    tree = ROOT/'third_party/m110-modem'
    for name in ('m110d', 'channel'):
        (out/name).mkdir(parents=True, exist_ok=True)
    channel = (tree/'src/channel/appe_channel.h').read_text()
    (out/'channel/appe_channel.h').write_text(replace(
        channel, 'return cd(normal(), normal()) * std::sqrt(0.5);',
        'double im = normal(); double re = normal(); return cd(re, im) * std::sqrt(0.5);'))
    rx = (tree/'src/m110d/appd_rx.h').read_text()
    ctor = '    explicit AppDRx(RxOptions o) : opt_(o) {}'
    acquire = '        if (!acquire_and_read(r)) return r;'
    rx = replace(rx, ctor, ctor+'\n'+(HERE/'cw02_gate.inc').read_text())
    rx = replace(rx, acquire, acquire+'\n        if (cw02_filter && !cw02_confirm(r)) return r;')
    (out/'m110d/appd_rx.h').write_text(rx)
    tx = (tree/'test/110d/wid0_ber_fixture.cpp').read_text().split('int main(')[0]
    tx = replace(tx, '#include "io/wav_file.h"', '').replace('m110a::sample_t', 'double')
    tx = replace(tx, 'kLongInterleaver = 3;', 'kLongInterleaver = 1;')
    tx = replace(tx, 'kPreambleFrames = 20;', 'kPreambleFrames = 3;')
    main = (HERE/'cw01_stock.cpp').read_text().split('        auto input = audio;')[0]
    main = replace(main, 'burst(truth, 0)', 'burst(truth, mode == "other" || mode == "othercw")')
    main = replace(main, 'mode == "cw" ||', 'mode == "cw" || mode == "othercw" ||')
    source = tx+'\n'+main+(HERE/'cw02_pair.inc').read_text()
    (out/'main.cpp').write_text(transform(source) if transform else source)
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(tree/'src'), '-I'+str(HERE), out/'main.cpp',
                    '-o', out/'pair'], check=True, timeout=90)
    (out/'pin').write_text(pin(out, sources))


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def pin(out, sources=SOURCES):
    return ' '.join([digest(out/'pair')] + [digest(HERE/f) for f in sources])


def roster(base):
    check(base in BASES, 'base')
    for i in range(16):
        modes = (('cw', 'dual', 'sweep') if i < 8 else ('clean',) if i < 10 else
                 ('null', 'nullcw') if i < 14 else ('other', 'othercw'))
        for mode in modes:
            yield base+i, mode, '10' if (i+int(mode in ('dual', 'nullcw', 'othercw'))) % 2 else '01'


def collect(out, base, *, schedule=roster, sources=SOURCES):
    check((out/'pin').read_text() == pin(out, sources), 'build changed')
    for seed, mode, order in schedule(base):
        path = out/f'{seed}-{mode}.json'
        if path.exists():
            check(json.loads(path.read_text())[:3] == [seed, mode, order], 'receipt')
            continue
        with TemporaryDirectory(dir=out) as tmp:
            wave = Path(tmp)/'wave'
            p = subprocess.run([out/'pair', str(seed), mode, order, wave],
                               capture_output=True, text=True, check=True, timeout=32)
            check(not p.stderr and len(p.stdout.splitlines()) == 3, 'capture')
            rec = Path(tmp)/'pair'
            rec.write_text(json.dumps([seed, mode, order, digest(wave), p.stdout.splitlines()]))
            rec.rename(path)
            print(seed, mode, flush=True)


def fields(xs):
    check(len(xs) == 10, 'result width')
    a, v, w, il, k, attempt, eom, end, blocks = map(int, xs[:-1])
    data = b'' if xs[-1] == '-' else bytes.fromhex(xs[-1])
    check(all(f in (0, 1) for f in (a, v, attempt, eom)), 'flags')
    check((not v or (a and 0 <= w < 16 and 0 <= il < 4 and k in (7, 9))) and
          (not attempt or v) and blocks >= 0 and
          (not (blocks or data or eom) or attempt) and
          (end >= 0 if eom else end == -1), 'inconsistent decoder counters')
    return (a, v, w, il, k, attempt, eom, end, blocks, data)


def parse(line, arm):
    xs = line.split()
    check(len(xs) == 26 and xs[0] == arm, 'arm identity')
    fit, mask, fallback, cpu, peak = map(int, xs[1:6])
    check(0 <= mask <= 7 and min(cpu, peak) > 0 and (not fit or arm == '1'), 'cost or mask')
    first, final = fields(xs[6:16]), fields(xs[16:])
    check(fallback == int(bool(fit) and not first[6]), 'fallback flag')
    check(fallback or first == final, 'substitution')
    check(not mask or (fit and first[:5] == (1, 1, 0, 1, 7)), 'false confirmation')
    check(not fit or first[5] == int(mask.bit_count() >= 2), 'admission mismatch')
    return fit, mask, fallback, cpu, peak, first, final


def classify(x, truth, wid):
    if not x[6]:
        return 'M'
    return 'E' if (x[:6] == (1, 1, wid, 1, 7, 1) and x[7] == 8*len(truth) and
                   x[8] > 0 and x[9] == truth) else 'W'


def audit(rows, base, *, schedule=roster, target='cw'):
    counts, costs, reasons, changes = Counter(), Counter(), [], []
    masks, twins, digests, ordinary = Counter(), {}, set(), {}
    for row, key in zip(rows, schedule(base), strict=True):
        seed, mode, order, sha, lines = row
        check((seed, mode, order) == key and len(lines) == 3, 'row identity')
        check(len(sha) == 64 and len(bytes.fromhex(sha)) == 32 and sha not in digests, 'audio')
        digests.add(sha)
        truth = bytes.fromhex(lines[0])
        check(len(truth) == 15-seed%2 and twins.setdefault(seed, truth) == truth, 'truth')
        arms = {tag: parse(line, tag) for tag, line in zip(order, lines[1:], strict=True)}
        old = arms['0'][-1]
        fit, mask, fallback, cpu, peak, first, new = arms['1']
        check(not fallback or old == new, 'stock fallback changed')
        check(fit or old == new, 'bypass changed')
        costs['stock_ns'] += arms['0'][3]
        costs['trial_ns'] += cpu
        costs['peak_kib'] = max(costs['peak_kib'], peak, arms['0'][4])
        tone = mode in (target, 'null'+target, 'other'+target)
        noise = mode.startswith('null')
        other = mode.startswith('other')
        def reject(condition, reason):
            if condition:
                reasons.append([seed, mode, reason])
        reject(bool(fit) != tone, 'fit scope')
        if fit:
            masks[mode+'_'+str(mask)] += 1
            costs[mode+'_attempt'] += first[5]
            costs[mode+'_fallback'] += fallback
            costs[mode+'_id'] += first[1]
            costs[mode+'_acq'] += first[0]
        if noise:
            reject(any(x[1] or x[5] or x[6] or x[8] or x[9] for x in (old, first, new)),
                   'noise ID or escalation')
        if other:
            reject((fit and first[5]) or old != new, 'non-target changed')
        a, b = (classify(x, truth, int(other)) for x in (old, new))
        counts[mode+'_'+a+b] += 1
        if mode == 'dual':
            ordinary[seed] = a+b
        if old != new:
            changes.append([seed, mode, a+b, mask, old[7], new[7]])
        reject(old[0] and not new[0], 'lost acquisition')
        reject(old[6] and old[7] != new[7], 'moved marker')
        reject(a == 'E' and b != 'E', 'exact loss')
        reject(b == 'W' and (a != 'W' or old[9] != new[9]), 'new or changed wrong')
        reject(a == b == 'M' and old[9] != new[9], 'fragment changed')
        reject(mode == 'clean' and a+b != 'EE', 'clean failure')
    repairs = [s for s, m, pair, *_ in changes if m == target and pair == 'WE' and ordinary[s] == 'EE']
    return dict(base=base, pairs=len(digests), transitions=counts, changes=changes, errors=reasons,
                repairs=repairs, masks=masks, costs=costs,
                net=sum(counts[target+'_'+p] for p in ['WE', 'ME'])-sum(counts[target+'_'+p] for p in ['EW', 'EM']))


def report(out, base):
    rows = [json.loads((out/f'{s}-{m}.json').read_text()) for s, m, _ in roster(base)]
    r = audit(rows, base)
    print(json.dumps(r, sort_keys=True), flush=True)
    return r


def gate(results):
    return tuple(r['base'] for r in results) == BASES and all(r['pairs'] == 38 and not r['errors'] and r['net'] > 0
                                     for r in results) and any(r['repairs'] for r in results)


if __name__ == '__main__':
    directory = Path(sys.argv[1]).resolve()
    check(not directory.is_relative_to(ROOT), 'use a directory outside Git')
    if not (directory/'pin').exists():
        build(directory)
    results, hashes = [], set()
    for base in BASES:
        collect(directory, base)
        for seed, mode, _ in roster(base):
            sha = json.loads((directory/f'{seed}-{mode}.json').read_text())[3]
            check(sha not in hashes, 'reused audio')
            hashes.add(sha)
        result = report(directory, base)
        results.append(result)
        if result['errors'] or result['net'] <= 0:
            break
    print('Preliminary gate:', 'PASS' if gate(results) else 'HOLD')
