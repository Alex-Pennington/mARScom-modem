# SPDX-License-Identifier: GPL-3.0-or-later
"""CW62. Record native word-two recovery decisions on paired offline inputs."""
from array import array
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw61
from cw61_audit import recovery_scope, error_counts
import cw49
import cw59

FILES = cw61.FILES + ('cw61_audit.py', 'cw62.py')
SEEDS = (26143204, 26143304)
BYPASS = {'combined': 'dip', 'dip': 'dual', 'third': 'dual', 'dual': 'clean'}


def render(source):
    main = replace(cw61.render(source), 'std::pow(10., -.2)', 'std::pow(10., -.3)')
    mid = '    const auto mid = thread_ns();'
    # Copy after the timed stock decode and before any alternative decode.
    main = replace(main, mid, mid + """
    const bool seen62 = cw06_words.size() >= 2;
    const Cw06Word word62 = seen62 ? cw06_words[1] : Cw06Word{};
    if (seen62 && word62.arm != 0) return 9;""")
    tag = '#include "cw59_observe.inc"'
    return replace(main, tag, tag + """
    std::printf("recovery62 %d %d %d %d %d %lld %lld %lld\\n", int(seen62),
                word62.entered, word62.fresh, word62.delay, word62.called,
                word62.first, word62.second, word62.last);""")


def instrument(source):
    fields = '    long long first = -1, second = -1, last = -1;'
    source = replace(source, fields, fields + """
    int entered = 0, fresh = 0, delay = 0, called = 0;""")
    measure = '            if (!recovery_delay_measured) {'
    source = replace(source, measure, """            cw06_words.back().entered = 1;
""" + measure + """
                cw06_words.back().fresh = 1;""")
    source = replace(source, '            if (recovery_delay)', """            cw06_words.back().delay = recovery_delay;
            if (recovery_delay) {
                cw06_words.back().called = 1;""")
    end = 's1, s2, code, refined, ip->increment);'
    return replace(source, end, end + '\n            }')


def build(out, previous, base, shadow, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in (
            (source, cw59.cw08.FILES, cw59.cw29.cw23.cw15.OBSERVER),
            (shadow, cw59.cw18.FILES, cw59.cw29.cw19.SHADOW),
            (base, cw49.FILES, cw59.cw58.PINS),
            (previous, cw59.FILES, cw61.PRIOR)):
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
    (out/'m110d').mkdir()
    rx, walsh = 'm110d/appd_rx.h', 'm110d/appd_walsh.h'
    (out/rx).write_bytes((previous/rx).read_bytes())
    (out/walsh).write_text(instrument((base/walsh).read_text()))
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    *['-I'+str(d) for d in (out, previous, base, shadow, source, tree, HERE)],
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for j, seed in enumerate(SEEDS):
        for k, mode in enumerate(cw59.MODES):
            for odd in (0, 1):
                yield seed+odd, mode, (j+k+odd) % 2


def samples(w, mode):
    if mode != 'dip':
        return cw61.samples(w, mode)
    y, a, z = w['dip'], w['dual'], w['null']
    lo, hi = cw61.START, cw61.STOP
    check(len(y) == 31232 and y != a and y[:lo] == a[:lo] and y[hi:] == a[hi:], 'dip scope')
    for i in range(lo, hi):
        g = min(1., (i-lo)/96., (hi-1-i)/96.)
        change = (10**(-.3)-1)*g*(a[i]-z[i])
        check(abs(y[i]-a[i]-change) < 1e-12, 'dip placement')


def recovery(lines):
    """Check native call instrumentation against the pre-existing packed trace."""
    tag, *data = lines[-1].split()
    seen, entered, fresh, delay, called, a, b, c = map(int, data)
    check(tag == 'recovery62' and {seen, entered, fresh, called} <= {0, 1}
          and fresh <= entered and (entered or delay == 0)
          and called == int(delay != 0), 'call evidence')
    end = next(i for i, s in enumerate(lines) if s.startswith(('local ', 'observer ')))
    native = [s for s in lines[4:end] if s.startswith('0 ') and len(s.split()) == 7]
    check(seen == int(len(native) >= 2), 'word count')
    if not seen:
        check(not entered and a == b == c == -1, 'absent word')
        return None
    check([a, b, c] == list(map(int, native[1].split()[4:])), 'trace mismatch')
    q, eligible = recovery_scope(native)
    alt = int(native[1].split()[2])
    if c == -1:
        check(not entered and b == -1, 'unfinished word')
        return None
    check(entered == int(eligible) and (called or b == c) and
          all(0 <= x < 2**40 for x in (a, b, c)), 'inconsistent recovery')
    return q, alt, entered, fresh, delay, called, (a, b, c)


def change(words, ref):
    a, b, c = words
    return dict(errors=error_counts(words, ref), fixed=((b ^ ref) & (b ^ c)).bit_count(),
                added=((c ^ ref) & (b ^ c)).bit_count(),
                retained=((b ^ ref) & (c ^ ref)).bit_count())


def observation(rows, n, mode, msg, saved):
    left, right = [recovery(lines) for lines, _ in rows]
    if not mode.startswith('null'):
        check(left == right, 'guard changed recovery')
    for lines, _ in rows:
        lines.pop()
    saved[n, mode] = left
    t = Counter()
    if mode not in cw49.cw45.SIGNALS or left is None:
        return t
    q, alt, entered, fresh, delay, called, words = left
    bypass = saved[n, BYPASS[mode]]
    ref = int.from_bytes(msg[5:10], 'big')
    effects = change(words, ref)
    changed = called and words[1] != words[2]
    print('native62', n, mode, q, alt, entered, fresh, delay, called, effects,
          'control', BYPASS[mode], None if bypass is None else change(bypass[-1], ref), flush=True)
    t.update(words=1, entered=entered, fresh=fresh, calls=called, changed=int(changed),
             matched=int(changed and bypass is not None), fixed=effects['fixed'],
             added=effects['added'], retained=effects['retained'])
    return t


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
    saved = {}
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
        extra = observation(rows, n, m, msg, saved)
        extra.update(cw61.exposure(rows, m, msg))
        if extra:
            print('exposure', n, m, dict(extra), flush=True)
        # Never allow a diagnostic result to remove an existing hold.
        truth, t = cw59.inspect(rows, n, m, h)
        check(truth == msg and not extra['false_flags'], 'truth or false flag')
        check(not any(t[k] for k in t if len(k) == 4 and 'W' in k), 'wrong delivery')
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
    if not total['matched']:
        print('Inconclusive. No changed word under nonzero delay with matched control.')
        return 3
    print('Changed word with matched control. Observation only.')
    return 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 7, 'build arguments')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify', 'resume'), 'usage')
        sys.exit(collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[1]))
