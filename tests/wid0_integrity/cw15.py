# SPDX-License-Identifier: GPL-3.0-or-later
"""CW15. Move one chirp from a payload word to the marker with no receiver hints."""
from array import array
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import cw08
from cw01_stock import check, HERE, ROOT, PINS
from cw02 import digest, pin

FILES = cw08.FILES + ('cw15.py',)
OBSERVER = {
    'main.cpp': '7a7d9db85792a95995013fb896c0ca64cb23bc8394543090102261429587b010',
    'channel/appe_channel.h': 'ed1c493271d2c65eac23b477a3e3d92bf54cb6e293be9f594d7b2fe20700d80e',
    'm110d/appd_rx.h': '0035608f7cccdc86d23f814aabd04b58d9f70994e6f592ddc7be02bb1c94d927',
    'm110d/appd_walsh.h': '141e77b7a947691c4422a4a49e3c3be3160ebd2dc70ccb88eeb9b6224e85901e',
}
PRIMARY = ('dual', 'third', 'marker', 'both')
MODES = (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw')
START, WIDTH = 19072, 5120

# Replace only the added interference. Copy the same samples into either slot.
PULSE = """
        if (mode == "third" || mode == "marker" || mode == "both" || mode == "nullcw") {
            if (audio.size() != 31232) return 6;
            const double amp = std::sqrt(2*stats.span.power*std::pow(10., .3));
            for (int i = 0; i < 5120; ++i) {
                const double t = 19072.+i;
                const double f = 1638.+120.*t/31231.;
                const double edge = std::min({1., i/96., (5119-i)/96.});
                const double x = edge*amp*std::cos(2.92+cw01::tau*f*t/kSampleRate);
                if (mode != "marker") audio[19072+i] += x;
                if (mode != "third") audio[24192+i] += x;
            }
        }"""


def build(out, source):
    check(not out.exists() and not source.is_relative_to(ROOT), 'external build')
    check((source/'pin').read_text() == pin(source, cw08.FILES), 'observer')
    for name, sha in OBSERVER.items():
        check(digest(source/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    s = (source/'main.cpp').read_text()
    i = s.index('\n        if (mode == "late"')
    j = s.index(' else if (mode != "cut"', i)
    (out/'main.cpp').write_text(s[:i]+PULSE+s[j:])
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(source), '-I'+str(tree), '-I'+str(HERE), out/'main.cpp',
                    '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster(group):
    check(group in (0, 1), 'group')
    for seed in (26128704+200*group, 26128804+200*group):
        for mode in MODES:
            yield seed, mode


def verify_pulse(waves):
    base, third, marker, both = (waves[k] for k in PRIMARY)
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in waves.values()), 'samples')
    a, b, c = START, START+WIDTH, START+2*WIDTH
    check(third[:a] == base[:a] and third[b:] == base[b:] and
          marker[:b] == base[:b] and marker[c:] == base[c:] and
          both == third[:b]+marker[b:], 'leakage')
    delta = [third[i]-base[i] for i in range(a, b)]
    check(max(map(abs, delta)) > 1.e-8 and
          max(abs(delta[i]-(marker[b+i]-base[b+i])) for i in range(WIDTH)) < 1.e-12,
          'chirp mismatch')


def isolated(rows, truth):
    ordinary, third, marker, _ = (rows[k] for k in PRIMARY)
    def native(x):
        return (cw08.c.target(x) and x.raw == 17 and x.attempt and x.eom
                and x.end == 120 and len(x.got) == 15)
    return (native(ordinary) and ordinary.got == truth and native(third)
            and third.got[:10] == truth[:10] and third.got != truth
            and cw08.c.target(marker) and marker.raw == 17 and marker.attempt
            and marker.got.startswith(truth) and (not marker.eom or native(marker)))


def inspect(n, m, lines):
    counts, pair, activity, words = cw08.audit(n, m, lines)
    x = cw08.c.parse(lines[1])
    check(not counts['new_wrong'] and not counts['losses']
          and counts['proposed'] == counts['corrected'], 'unsafe proposal')
    if m in ('dual', 'clean', 'other'):
        check(pair == 'EE', 'positive control')
    if m not in PRIMARY and m != 'clean':
        check(not counts['confirmed'] and not counts['retries'], 'control activation')
    if m in PRIMARY:
        counts['primary_'+pair] = 1
        wrong = pair[0] == 'W'
        native = (cw08.c.target(x) and x.raw == 17 and x.attempt and x.eom and
                  x.end == 120 and len(x.got) == 15)
        counts['native_wrong'] = int(wrong and native)
        counts['eligible_wrong'] = int(wrong and native and counts['confirmed'])
        counts['active_wrong'] = int(counts['eligible_wrong'] and counts['retries'] == 2)
        if counts['proposed']:
            check(counts['active_wrong'] and counts['paired_ends'] and pair == 'WE', 'proposal')
    print(pair, activity, [(r[1], r[2], r[-1]) for r in words if r[0] == 0 and r[1] >= 2], flush=True)
    return counts, x


def run_group(out, build, group, key, verify, seen, messages):
    totals, signals, rows = Counter(), {}, {}
    for n, m in roster(group):
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                check(not proc.stderr, 'stderr')
                row = [key, n, m, digest(wave), proc.stdout.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if m in PRIMARY:
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts, x = inspect(n, m, lines)
        rows.setdefault(n, {})[m] = x
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        verify_pulse(waves)
        totals['isolated'] += int(isolated(rows[seed], bytes.fromhex(messages[seed])))
    print(group, dict(totals), flush=True)
    check(len(rows) == 2 and totals['records'] == 18, 'coverage')
    check(2*totals['extra_ns'] <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return totals['isolated'] > 0


def collect(out, build, group, verify):
    check(group in (0, 1) and not out.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    for g in range(group+1):
        if not run_group(out, build, g, key, verify or g < group, seen, messages):
            print('HOLD: no isolated third-word wrong')
            return False
    return True


if __name__ == '__main__':
    out = Path(sys.argv[1]).resolve()
    check(not out.is_relative_to(ROOT), 'external data only')
    source = Path(sys.argv[2]).resolve()
    check(len(sys.argv) >= 4 and sys.argv[4:] in ([], ['--verify']), 'arguments')
    if sys.argv[3:] == ['build']:
        build(out, source)
    elif not collect(out, source, int(sys.argv[3]), bool(sys.argv[4:])):
        sys.exit(3)
