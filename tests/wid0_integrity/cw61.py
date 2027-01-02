# SPDX-License-Identifier: GPL-3.0-or-later
"""CW61. Look for false word-two conflicts on exact, competing native decisions."""
from array import array
from collections import Counter
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
from cw60_audit import paired_flag
import cw49
import cw59

FILES = cw59.FILES + ('cw60_audit.py', 'cw61.py')
SEEDS = (26143004, 26143104)
START, STOP = 13952, 19072
PRIOR = {
    'main.cpp': '11e1c1c3f7c873ed2387750f2782e6bfb12d14320306015abd84e145b41db204',
    'm110d/appd_rx.h': '95e8245edb825ff5c876ef4b50e3b42bf6e4fc9397c812a6f5db2dc0993f44c5',
}


def render(source):
    """Move only the end of the injected sweep. Keep phase at each sample."""
    before, sep, after = source.partition('    const auto begin = thread_ns();')
    check(sep and after.endswith('#include "cw59_observe.inc"\n}\n'), 'receiver boundary')
    before = replace(before, 'order == "10" ? 10240 : 5120', '5120')
    before = replace(before, '24192.-span+i', '19072.-span+i')
    before = replace(before, '24192-span+i', '19072-span+i')
    return before+sep+after


def build(out, previous, base, shadow, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in (
            (source, cw59.cw08.FILES, cw59.cw29.cw23.cw15.OBSERVER),
            (shadow, cw59.cw18.FILES, cw59.cw29.cw19.SHADOW),
            (base, cw49.FILES, cw59.cw58.PINS),
            (previous, cw59.FILES, PRIOR)):
        key = pin(folder, files)
        saved = (folder/'pin').read_text()
        check(not folder.is_relative_to(ROOT) and
              (saved == key or (folder == previous and saved == cw59.first_pin(key))), 'input pin')
        for name, h in hashes.items():
            check(digest(folder/name) == h, 'input source')
    for name, h in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+name) == h and not git('status', '--porcelain', '--', name),
              name)
    main = render((previous/'main.cpp').read_text())
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in (previous, base, shadow, source, tree, HERE)],
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for j, seed in enumerate(SEEDS):
        for k, mode in enumerate(cw59.MODES):
            for odd in (0, 1):
                yield seed+odd, mode, (j+k+odd) % 2


def basis(i):
    edge = min(1., (i-START)/96., (STOP-1-i)/96.)
    return edge*math.cos(2.92+math.tau*(1638.+120.*i/31231.)*i/9600.)


def samples(w, mode):
    if mode not in ('nullcw', 'third', 'combined', 'partial'):
        cw59.samples(w, mode)
        return
    y = w[mode]
    count = 26752 if mode == 'partial' else 31232
    ref = w[{'nullcw': 'null', 'third': 'dual'}.get(mode, 'dip')]
    check(len(y) == count and y[:START] == ref[:START] and y[STOP:] == ref[STOP:count],
          'outside word two')
    if mode == 'nullcw':
        # Estimate only scale. Check every sample against the prescribed phase and ramps.
        idx = max(range(START, STOP), key=lambda i: abs(basis(i)))
        scale = (y[idx]-ref[idx])/basis(idx)
        check(math.isfinite(scale) and scale > 0, 'sweep scale')
        check(all(abs(y[i]-ref[i]-scale*basis(i)) < 1.e-12 for i in range(START, STOP)),
              'sweep shape')
    else:
        check(all(abs((y[i]-ref[i])-(w['nullcw'][i]-w['null'][i])) < 1.e-12
                  for i in range(START, STOP)), 'unmatched interference')
        if mode == 'combined':
            check(w['partial'] == y[:26752], 'stress cut')


def competition(lines):
    """Compare packed first and rescored words, never just their Hamming weights."""
    j = next(k for k, line in enumerate(lines) if line.startswith('local '))
    stages = [s.split() for s in lines[4:j] if s.startswith('0 ') and len(s.split()) == 7]
    check(len(stages) >= 2, 'missing native trace')
    first, second, final = map(int, stages[1][4:])
    payload = bytes.fromhex(lines[2].split()[17])
    check(len(payload) >= 10 and final == int.from_bytes(payload[5:10], 'big')
          and all(0 <= x < 2**40 for x in (first, second, final)), 'wrong native trace')
    return first != second


def exposure(rows, mode, msg):
    if mode not in cw49.cw45.SIGNALS:
        return Counter()
    flag = paired_flag(rows)
    lines = rows[0][0]
    x = cw59.cw05.parse(lines[2])
    if not x.eom:
        return Counter()
    exact = cw59.cw05.classify(x, msg) == 'E' and x.raw == 17
    competing = competition(lines) if exact else False
    _, _, _, (times, observations, _) = cw59.split(rows[0], 0)
    both = all(v.attempt and v.eom for _, _, v in observations)
    target = exact and competing and both
    aligned = times[0] == times[1] == times[2] and times[3:] == [0]*3
    return Counter(exact=int(exact), competing=int(competing), exact_both=int(exact and both),
                   exposed=int(target), aligned_exposed=int(target and aligned),
                   false_flags=int(exact and flag))


def archive(root):
    labels = [f'{n}-{mode}' for n, mode, _ in roster()]
    present = {p.name for p in root.iterdir()}
    check(present == set(labels[:len(present)]), 'noncontiguous archive')
    return len(present)


def collect(root, build_dir, action):
    check(not root.is_relative_to(ROOT) and not build_dir.is_relative_to(ROOT), 'external only')
    key = pin(build_dir, FILES)
    check((build_dir/'pin').read_text() == key, 'build drift')
    if action == 'run':
        root.mkdir(mode=0o700)
    count = archive(root)
    waves, messages, seen = {}, {}, set()
    draw, total = Counter(), Counter()
    for j, (n, mode, first) in enumerate(roster()):
        p = root/f'{n}-{mode}'
        if j >= count:
            check(action != 'verify' and not p.exists(), 'missing or concurrent row')
            cw49.capture(p, build_dir, key, n, mode, first)
        stamp, seed, m, arm, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, m, arm) == (key, n, mode, first) and len(rows) == 2
              and h not in seen and digest(p/'wave') == h, 'receipt')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'payload drift')
        if m == 'null' and n % 2:
            cw49.cw45.common(waves[n-1]['null'], w['null'], messages[n-1], msg)
        extra = exposure(rows, m, msg)
        if extra:
            print('exposure', n, m, dict(extra), flush=True)
        # Never allow a diagnostic result to remove an existing hold.
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'], 'truth or false flag')
        t.update(extra)
        draw['peak'] = max(draw['peak'], t.pop('peak'))
        draw.update(t)
        if m == 'combined' and n % 2:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 20 and draw['positive'] == draw['noise'] == draw['cut'] == 4,
                  'draw coverage')
            check(2*(draw['cw49_ns']+draw['observer_ns']) <= 3*draw['native_ns'], 'CPU')
            total['peak'] = max(total['peak'], draw.pop('peak'))
            total.update(draw)
            draw.clear()
    check(archive(root) == len(seen) == 40 and len({x[:14] for x in messages.values()}) == 2,
          'final coverage')
    print('total', dict(total), flush=True)
    if not total['exposed']:
        print('Inconclusive. No eligible exact competing control.')
        return 3
    print('Exposed. No false flag on these controls only.')
    return 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 7, 'build arguments')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
        sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1]))
