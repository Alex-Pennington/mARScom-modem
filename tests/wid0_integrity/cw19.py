# SPDX-License-Identifier: GPL-3.0-or-later
"""CW19. Factorial test of third-word signal loss and interference."""
from array import array
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw08
import cw15
import cw18

FILES = cw18.FILES + ('cw19.py',)
PRIMARY = ('dual', 'dip', 'third', 'combined')
SEEDS = (26129504, 26129604)
SHADOW = {
    'main.cpp': 'b7a45365ce1f6d6e2c334f7d48c6feda22265831f5ad5273648162c5cc99e5af',
    'm110d/appd_rx.h': 'f5567971496bde94e3257c6589cb024b4b1502e38c0d8350835c38023ee823e6',
}

# Use stream 1 twice with the same initial state and linear filter.
# Subtract the filtered noise only when constructing the signal perturbation.
DIP = """
        if (mode == "dip" || mode == "combined") {
            if (audio.size() != 31232) return 6;
            appe::Rng noise(seed, 1);
            std::vector<double> z(audio.size());
            for (auto& x : z) x = std::sqrt(stats.noise_var)*noise.normal();
            appe::run_biquads(appe::audio_filter(cfg, kSampleRate), z);
            for (int i = 0; i < 5120; ++i) {
                const double edge = std::min({1., i/96., (5119-i)/96.});
                const int j = 19072+i;
                audio[j] += (std::pow(10., -.4)-1.)*edge*(audio[j]-z[j]);
            }
        }
"""


def build(out, observer, source):
    check(not out.exists() and not any(x.is_relative_to(ROOT) for x in (observer, source)), 'build')
    for directory, files, hashes in [(source, cw08.FILES, cw15.OBSERVER),
                                     (observer, cw18.FILES, SHADOW)]:
        check((directory/'pin').read_text() == pin(directory, files), 'pin')
        for name, sha in hashes.items():
            check(digest(directory/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    out.mkdir(mode=0o700)
    pulse = replace(cw15.PULSE, 'mode == "marker" || mode == "both"', 'mode == "combined"')
    pulse = replace(pulse, 'if (mode != "marker") ', '')
    pulse = replace(pulse, '                if (mode != "third") audio[24192+i] += x;', '')
    s = replace((observer/'main.cpp').read_text(), cw15.PULSE, DIP+pulse)
    s = replace(s, 'else if (mode != "cut"', 'else if (mode != "dip" && mode != "cut"')
    (out/'main.cpp').write_text(s)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def roster():
    for n in SEEDS:
        for m in (*PRIMARY, 'clean', 'other', 'cut', 'null', 'nullcw'):
            yield n, m


def verify_inputs(waves):
    a, b, c, d, z, t = (waves[m] for m in (*PRIMARY, 'null', 'nullcw'))
    check(all(len(v) == 31232 and all(map(math.isfinite, v)) for v in waves.values()), 'samples')
    lo, hi = 19072, 24192
    for v in (b, c, d):
        check(v[:lo] == a[:lo] and v[hi:] == a[hi:], 'outside third word')
    check(z[:lo] == t[:lo] and z[hi:] == t[hi:], 'noise')
    check(a != b and c != a and t != z, 'missing stress')
    for i in range(lo, hi):
        edge = min(1., (i-lo)/96., (hi-1-i)/96.)
        expected = (10**(-.4)-1)*edge*(a[i]-z[i])
        check(abs(b[i]-a[i]-expected) < 1.e-12, 'signal dip')
        check(abs((c[i]-a[i])-(t[i]-z[i])) < 1.e-12 and
              abs((d[i]-b[i])-(c[i]-a[i])) < 1.e-12, 'interference')


def attributed(rows, truth):
    if any(cw08.c.classify(rows[m], truth) != 'E' for m in PRIMARY[:-1]):
        return False
    x = rows['combined']
    return (cw08.c.target(x) and x.raw == 17 and x.attempt and x.eom and x.end == 120 and
            len(x.got) == 15 and x.got[:10] == truth[:10] and x.got != truth)


def inspect(n, mode, lines, records):
    mask, length, both, ns, views = cw18.evidence(records)
    counts, pair, activity, words = cw08.audit(n, mode, lines)
    x = cw08.c.parse(lines[1])
    check(not counts['new_wrong'] and not counts['losses']
          and counts['proposed'] == counts['corrected'], 'unsafe proposal')
    if mode in ('dual', 'clean', 'other'):
        check(pair == 'EE', 'positive control')
    if mode not in PRIMARY and mode != 'clean':
        check(not counts['confirmed'] and not counts['retries'] and length < 8 and
              (mode == 'cut' or not mask), 'control')
    if x.eom and len(x.got) >= 15 and cw08.c.target(x):
        check(mask == int(lines[0].split()[-1]) and [a[:2] for a in views] ==
              [a[:2] for a in activity], 'activity')
    if mode in PRIMARY:
        counts['primary_'+pair] = 1
        counts['eligible_wrong'] = int(pair[0] == 'W' and counts['confirmed'] and
                                       x.raw == 17 and x.end == 120 and len(x.got) == 15)
        counts['active_wrong'] = int(counts['eligible_wrong'] and both)
        counts['local_'+mode] = int(length >= 8)
    counts['scan_ns'] = ns
    print(pair, 'local', length, 'global', both, 'header', mask,
          [r for r in words if r[1] == 2], flush=True)
    return counts, x


def collect(out, build, verify):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'observer changed')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    totals, signals, rows = Counter(), {}, {}
    for n, m in roster():
        folder = out/f'{n}-{m}'
        if not verify and not folder.exists():
            with TemporaryDirectory(dir=out) as tmp:
                stage = Path(tmp)/'row'
                stage.mkdir()
                wave = stage/'wave'
                proc = subprocess.run([build/'pair', str(n), m, '01', wave], text=True,
                                      capture_output=True, timeout=20, check=True)
                row = [key, n, m, digest(wave), proc.stdout.splitlines(), proc.stderr.splitlines()]
                (stage/'row.json').write_text(json.dumps(row))
                os.rename(stage, folder)
        k, seed, exposure, sha, lines, records = json.loads((folder/'row.json').read_text())
        check((k, seed, exposure) == (key, n, m) and sha not in seen
              and digest(folder/'wave') == sha, 'identity')
        seen.add(sha)
        msg = lines[0].split()[0]
        check(messages.setdefault(n, msg) == msg and len(set(messages.values())) == len(messages),
              'payload pairing')
        if m in (*PRIMARY, 'null', 'nullcw'):
            samples = array('d')
            samples.frombytes((folder/'wave').read_bytes())
            signals.setdefault(n, {})[m] = samples
        print(n, m, end=' ', flush=True)
        counts, x = inspect(n, m, lines, records)
        rows.setdefault(n, {})[m] = x
        peak = max(totals['rss'], counts.pop('rss'))
        counts.pop('base_rss')
        totals.update(counts)
        totals['rss'] = peak
    for seed, waves in signals.items():
        verify_inputs(waves)
        totals['attributed'] += int(attributed(rows[seed], bytes.fromhex(messages[seed])))
    print(dict(totals), flush=True)
    check(len(signals) == 2 and totals['records'] == 18, 'coverage')
    check(2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns'] and totals['rss'] <= 65536, 'cost')
    return totals['attributed'] > 0


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    check(not dest.is_relative_to(ROOT), 'external data only')
    src = Path(sys.argv[2]).resolve()
    if len(sys.argv) == 5 and sys.argv[4] == 'build':
        build(dest, src, Path(sys.argv[3]).resolve())
    else:
        check(sys.argv[3:] in ([], ['--verify']), 'arguments')
        if not collect(dest, src, bool(sys.argv[3:])):
            sys.exit(3)
