# SPDX-License-Identifier: GPL-3.0-or-later
"""CW69 disjoint comparison. Add a signal-only third-word dip to all four cells."""
from array import array
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys

from cw01_stock import HERE, ROOT, PINS, check
from cw02 import digest, pin, replace
import cw49
import cw59
import cw61
import cw62
import cw63
import cw69
from cw69 import A, B, C, CELLS, evidence
from cw69_audit import recount
from cw66_recount import cost, outcome

DRAWS = (26145704, 26145804)
FILES = cw69.FILES + ('cw69_fade.py',)
SOURCE = '4317f85d900fcd2688b52901140c39e71bd4528960e12a50ddbaceece9367d14'


def render(main):
    before, mark, after = cw69.cw69_build.render(main).partition('    const auto begin = thread_ns();')
    key = '                audio[j] += (std::pow(10., -.2)-1.)*edge*(audio[j]-z[j]);'
    before = replace(before, key, key+"""
                const int k = 19072+i;
                audio[k] += (std::pow(10., -.4)-1.)*edge*(audio[k]-z[k]);""")
    out = before+mark+after
    check(mark and sha256(out.encode()).hexdigest() == SOURCE, 'dual dip source')
    return out


def build(out, previous, observer, base, shadow, source):
    check(not out.exists() and all(not f.is_relative_to(ROOT)
                                  for f in (out, previous, observer, base, shadow, source)),
          'external build')
    cw63.pin_inputs(previous, previous/'pair')
    for folder, files, hashes in (
            (source, cw59.cw08.FILES, cw59.cw29.cw23.cw15.OBSERVER),
            (shadow, cw59.cw18.FILES, cw59.cw29.cw19.SHADOW),
            (base, cw59.cw49.FILES, cw59.cw58.PINS),
            (observer, cw59.FILES, cw63.cw61.PRIOR)):
        key = pin(folder, files)
        saved = (folder/'pin').read_text()
        check(saved == key or (folder == observer and saved == cw59.first_pin(key)), 'pin')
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
    includes = (previous, observer, base, shadow, source, tree, HERE)
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in includes], out/'main.cpp', '-o', out/'pair'],
                   check=True, timeout=80)
    (out/'pin').write_text(pin(out, FILES)+' '+digest(out/'main.cpp'))


def key(build):
    tag = pin(build, FILES)+' '+SOURCE
    check(digest(build/'main.cpp') == SOURCE and tag == (build/'pin').read_text(), 'pin')
    return tag


def samples(w, mode):
    if mode != 'dip':
        return cw69.samples(w, mode)
    y, a, z = w[mode], w['dual'], w['null']
    check(len(y) == len(a) == len(z) == 31232 and y[:A] == a[:A] and y[C:] == a[C:]
          and all(map(math.isfinite, y)), 'dual dip scope')
    for k, db in ((A, 4), (B, 8)):
        for i in range(k, k+5120):
            edge = min(1., (i-k)/96., (k+5119-i)/96.)
            scale = (10**(-db/20.)-1.)*edge
            check(abs((y[i]-a[i])-scale*(a[i]-z[i])) < 1e-12, 'signal-only fade')


def run(root, build, verify):
    check(all(not p.is_relative_to(ROOT) for p in (root, build)), 'external only')
    tag = key(build)
    if not verify:
        root.mkdir(mode=0o700)
    expected = [f'{n}-{m}' for n, m, _ in cw69.roster(DRAWS)]
    names = {p.name for p in root.iterdir()}
    check(names == set(expected[:len(names)]) and (names or not verify), 'prefix')
    waves, messages, seen = {}, {}, set()
    total, draw = Counter(), Counter()
    for j, (n, m, arm) in enumerate(cw69.roster(DRAWS), 1):
        p = root/f'{n}-{m}'
        if not verify:
            check(not p.exists(), 'concurrent capture')
            cw49.capture(p, build, tag, n, m, arm)
        check({v.name for v in p.iterdir()} == {'row.json', 'wave'}, 'pair files')
        stamp, seed, mode, first, h, rows = json.loads((p/'row.json').read_text())
        check((stamp, seed, mode, first) == (tag, n, m, arm) and len(rows) == 2
              and h not in seen and digest(p/'wave') == h, 'identity')
        seen.add(h)
        w = waves.setdefault(n, {})
        w[m] = array('d', (p/'wave').read_bytes())
        samples(w, m)
        msg = bytes.fromhex(rows[0][0][1].split()[0])
        check(messages.setdefault(n, msg) == msg, 'payload drift')
        if n % 2 and m == 'null':
            cw49.cw45.common(waves[n-1][m], w[m], messages[n-1], msg)
        state = outcome(rows, msg, m)
        trial, peak = cost(rows, False)
        r, s = [cw62.recovery(lines) for lines, _ in rows]
        check(m.startswith('null') or r == s, 'changed trace')
        for lines, _ in rows:
            lines.pop()
        scoring = 'third' if m == 'second' else m
        t = evidence(rows, n, m, msg)
        t.update(pairs=1, native_ns=int(rows[0][0][1].split()[1]), trial_ns=trial)
        t[state] += 1
        for counts in (total, draw):
            counts.update(t)
            counts['peak'] = max(peak, counts['peak'])
        print('pair', j, n, m, state, dict(t), flush=True)
        if r and m in CELLS:
            print('word2', n, m, r[:6], cw62.change(r[-1], int.from_bytes(msg[5:10], 'big')),
                  flush=True)
        check(not cw61.exposure(rows, scoring, msg)['false_flags'], 'false flag')
        truth, stats = cw59.inspect(rows, n, scoring, h)
        check(msg == truth and trial == stats['cw49_ns']+stats['observer_ns'] and
              peak == stats['peak'] <= 65536, 'receipt or resources')
        if j % 22 == 0:
            print('draw', n-1, dict(draw), flush=True)
            check(draw['pairs'] == 22 and 2*draw['trial_ns'] <= 3*draw['native_ns'], 'cost')
            draw.clear()
    check(len(seen) == len(list(root.iterdir())) == 44 and key(build) == tag and
          len({m[:14] for m in messages.values()}) == 2, 'coverage')
    print('total', dict(total))
    return 0 if total['adjacent_exposure'] else 3


if __name__ == '__main__':
    action, *args = sys.argv[1:]
    paths = [Path(x).resolve() for x in args]
    if action == 'build':
        build(*paths)
    elif action == 'audit':
        recount(*paths, draws=DRAWS)
    else:
        check(action in ('run', 'verify') and len(paths) == 2, 'usage')
        sys.exit(run(*paths, verify=action == 'verify'))
