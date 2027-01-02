# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline CW60 factorial diagnostic. Uses CW59 inputs and unchanged delivery gates."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw05
import cw49
import cw59

FILES = cw59.FILES + ('cw60.py', 'cw60.inc')
DRAWS = (26142804, 26142904)
FACTORS = ('tail', 'timing', 'carrier', 'rake')
POST = """
    const auto tick60 = thread_ns();
    const bool observe = audio.size() == 31232 && stock.acquired && stock.wid.checksum_ok &&
        stock.wid.raw == 17 && stock.payload_attempted && stock.blocks_decoded >= 3 &&
        (receiver.cw23_frames & (receiver.cw23_frames-1));
    if (observe) receiver.observe60(stock);
    const auto added60 = thread_ns() - tick60;
    if (getrusage(RUSAGE_SELF, &v)) return 5;
    std::printf("cost60 %lld %ld %d\\n", added60, v.ru_maxrss, int(observe));
}
"""


def portion(source, left, right):
    check(source.count(left) == source.count(right) == 1, 'loop anchor')
    lo, hi = source.index(left), source.index(right)
    check(lo < hi, 'order')
    return source[lo:hi]


def word_loop(walsh):
    """Use the exact tracking equations and energy metrics for one 40-bit word."""
    s = walsh[walsh.index('inline void decode_walsh('):]
    loop = portion(s, '    const int nbits = ip->bits;', '    std::vector<int> outbits;')
    loop += '    const long pos = in.start_sym + j * nsym * kWalshLen;\n'
    loop += portion(s, '    const double kPllA', '    double tau =')
    loop += portion(s, '    constexpr double kTimA', '    std::vector<cplx> g(')
    loop += portion(s, '    const double kFingA', '    double agree_sum =')
    loop += portion(s, '        std::vector<double> blk(nbits)', '        if (in.verbose)')
    loop += portion(s, '        // D.5.3.3.2 load', '        cw06_words.back().first')
    return replace(loop, '{ r.payload_skip_reason = "puncture length mismatch"; return; }',
                   'std::abort();')


def build(out, previous, base, shadow, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in (
            (source, cw59.cw08.FILES, cw59.cw29.cw23.cw15.OBSERVER),
            (shadow, cw59.cw18.FILES, cw59.cw29.cw19.SHADOW),
            (base, cw49.FILES, cw59.cw58.PINS),
            (previous, cw59.FILES, {
                'main.cpp': '11e1c1c3f7c873ed2387750f2782e6bfb12d14320306015abd84e145b41db204',
                'm110d/appd_rx.h': '95e8245edb825ff5c876ef4b50e3b42bf6e4fc9397c812a6f5db2dc0993f44c5'})):
        key = pin(folder, files)
        old = (folder/'pin').read_text()
        check(not folder.is_relative_to(ROOT) and
              (old == key or (folder == previous and old == cw59.first_pin(key))), 'source pin')
        for name, expected in hashes.items():
            check(digest(folder/name) == expected, name)
    for name, expected in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+name) == expected and not git('status', '--porcelain', '--', name),
              name)
    walsh = 'm110d/appd_walsh.h'
    rx = 'm110d/appd_rx.h'
    header = (previous/rx).read_text()
    anchor = '    mutable bool cw28_active = false;'
    header = replace(header, anchor, '#include "cw60.inc"\n'+anchor)
    main = (previous/'main.cpp').read_text()
    check(main.endswith('#include "cw59_observe.inc"\n}\n'), 'delivery drift')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    (out/rx).write_text(header)
    (out/walsh).write_bytes((base/walsh).read_bytes())
    (out/'cw60_word.inc').write_text(word_loop((base/walsh).read_text()))
    (out/'main.cpp').write_text(main[:-2]+POST)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in (out, base, shadow, source, tree, HERE)],
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for j, base in enumerate(DRAWS):
        for k, mode in enumerate(cw59.MODES):
            for odd in (0, 1):
                yield base+odd, mode, (j+k+odd) % 2


def split(row, n_samples):
    lines, logs = row
    tag, ns, peak, active = lines[-1].split()
    check(tag == 'cost60' and int(ns) >= 0 and 0 < int(peak) <= 65536, 'diagnostic cost')
    x = cw05.parse(lines[2])
    enable = (n_samples == 31232 and x.acq and x.ok and x.raw == 17 and x.attempt and
              x.blocks >= 3 and int(logs[-2].split()[1]).bit_count() >= 2)
    check(int(active) == int(bool(enable)), 'diagnostic scope')
    k, = [i for i, s in enumerate(lines) if s.startswith('native60 ')] if enable else [len(lines)-1]
    check(not any(line.startswith(('native60 ', 'filter60 ', 'state60 ', 'mix60 ', 'cost60 ')) for line in lines[:k]), 'diagnostic placement')
    return [lines[:k], logs], lines[k:-1], int(ns), int(peak)


def fields(items, label, count):
    row = next(items, '').split()
    check(len(row) == count+1 and row[0] == label, 'expected '+label)
    return row[1:]


def word(value):
    x = int(value)
    check(0 <= x < 1 << 40, '40-bit word')
    return x


def quality(value):
    x = float(value)
    check(math.isfinite(x) and x >= 0, 'quality')
    return x


def agree(rows, arm, expected, q):
    stages = [r.split() for r in rows if r.startswith(str(arm)+' ') and len(r.split()) == 7]
    check(len(stages) >= 3 and int(stages[2][4]) == expected
          and abs(quality(stages[2][1])-q) <= 1e-11, 'independent first pass')


def matrix(items, before, after, depth):
    data = {}
    for mask in range(16):
        idx, first, reach, q, da, db = fields(items, 'mix60', 6)
        check(int(idx) == mask and -128 <= int(reach) <= 128, 'mask or sample range')
        x, y = word(first), quality(q)
        a, b = quality(da), quality(db)
        if mask == 0:
            check((x, y) == before and int(reach) == depth and a == 0, 'restored native mismatch')
        if mask == 15:
            check((x, y) == after and b == 0, 'filtered mismatch')
        check((a > 0 or x == before[0]) and (b > 0 or x == after[0]), 'decision without input delta')
        data[mask] = (x, a, b, int(reach))
    return data


def effects(data):
    a, b = data[0][0], data[15][0]
    result = Counter(views=1, full_change=int(a != b), tail_soft=int(data[1][1] > 0),
                     state_soft=int(data[14][1] > 0), state_change=int(data[14][0] != a))
    for j, key in enumerate(FACTORS):
        bit = 1 << j
        result[key+'_alone'] = int(data[bit][0] != a)
        result[key+'_omit'] = int(data[15 ^ bit][0] != b)
        result[key+'_conditional'] = int(any(data[i][0] != data[i ^ bit][0]
                                               for i in range(16) if not i & bit))
        result[key+'_sufficient'] = int(a != b and data[bit][0] == b)
    result['state_sufficient'] = int(a != b and data[14][0] == b)
    return result


def inspect(row, diag, mode, msg, n):
    if not diag:
        return Counter()
    check(mode in (*cw49.cw45.SIGNALS, 'clean'), 'control exposure')
    lines, _ = row
    i, = [i for i, s in enumerate(lines) if s.startswith('observer ')]
    items = iter(diag)
    a, q, depth = fields(items, 'native60', 3)
    native = word(a), quality(q)
    depth = int(depth)
    check(-128 <= depth <= 128, 'native sample range')
    # The first arm-0 pass precedes the local copy (or prefix alternatives).
    agree(lines[6:i], 0, *native)
    truth = int.from_bytes((msg+cw59.audit.MARKER)[10:15], 'big')
    seen = Counter(exposed=1)
    observed = int(lines[i].split()[3])
    for arm, size in enumerate((256, 512), 1):
        fft, hits, windows = map(int, fields(items, 'filter60', 3))
        check(fft == size and 0 <= hits <= windows == 10240//size, 'FFT count')
        if observed:
            check(list(map(int, lines[i+arm].split()[:2])) == [hits, windows], 'CW59 activity')
        if 2*hits < windows:
            continue
        check(mode != 'clean', 'filtered clean control')
        b, q, *rest = fields(items, 'state60', 10)
        full = word(b), quality(q)
        state = list(map(float, rest))
        check(all(map(math.isfinite, state)) and min(state[4:]) >= 0, 'nonfinite state')
        if observed and int(lines[i+arm].split()[12]) >= 3:
            agree(lines[i+3:], arm, *full)
            seen['paired_reference'] += 1
        values = matrix(items, native, full, depth)
        metrics = effects(values)
        seen.update(metrics)
        errors = [(values[j][0] ^ truth).bit_count() for j in range(16)]
        print('cross', n, mode, fft, 'lookback', depth, 'delta_tau', round(state[1]-state[0], 6),
              'delta_wr', round(state[3]-state[2], 7), 'finger_distance', round(state[5], 6),
              'tail_soft_max', values[1][1], 'bits', errors,
              'differ', [j for j in range(16) if values[j][0] != native[0]],
              'match_full', [j for j in range(16) if values[j][0] == full[0]], flush=True)
    check(next(items, None) is None, 'trailing diagnostic')
    return seen


def evaluate(rows, n, m, h, samples):
    (a, diag, _, p), (b, peer, cpu, r) = [split(row, samples) for row in rows]
    check(diag == peer, 'paired diagnostic drift')
    msg, t = cw59.inspect([a, b], n, m, h)
    t['peak'] = max(t['peak'], p, r)
    t['diagnostic_ns'] = cpu
    t.update(inspect(a, diag, m, msg, n))
    return msg, t


def collect(root, build, action):
    check(not root.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    saved = (build/'pin').read_text()
    check(saved == key, 'build drift')
    if action == 'run':
        root.mkdir(mode=0o700)
    expected = {f'{n}-{m}' for n, m, _ in roster()}
    seen, messages, waves = set(), {}, {}
    total = Counter()
    labels = [f'{n}-{m}' for n, m, _ in roster()]
    present = {f.name for f in root.iterdir()}
    check(present == set(labels[:len(present)]), 'noncontiguous archive')
    for n, m, first in roster():
        p = root/f'{n}-{m}'
        if not p.exists():
            if action == 'verify':
                raise ValueError('incomplete archive')
            cw49.capture(p, build, key, n, m, first)
        k, seed, mode, arm, h, rows = json.loads((p/'row.json').read_text())
        check(k == key, 'receipt pin')
        check((seed, mode, arm) == (n, m, first) and len(rows) == 2 and
              h not in seen and digest(p/'wave') == h, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        cw59.samples(w, m)
        try:
            msg, t = evaluate(rows, n, m, h, len(w[m]))
        except Exception:
            print('HOLD at', n, m, 'prior only', dict(total), flush=True)
            raise
        check(messages.setdefault(n, msg) == msg, 'payload drift')
        total['peak'] = max(total['peak'], t.pop('peak'))
        total.update(t)
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        if m == 'combined' and n % 2:
            print('draw', n-1, dict(total), flush=True)
            check(total['pairs'] == 20 and total['positive'] == total['noise'] == total['cut'] == 4,
                  'coverage')
            check(2*(total['cw49_ns']+total['observer_ns']+total['diagnostic_ns']) <= 3*total['native_ns'], 'CPU')
            total.clear()
    check(len(seen) == len(expected) and len({m[:14] for m in messages.values()}) == len(DRAWS),
          'incomplete')
    print('Complete. Post-decision observations only.', flush=True)
    return 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 7, 'build arguments')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
        sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1]))
