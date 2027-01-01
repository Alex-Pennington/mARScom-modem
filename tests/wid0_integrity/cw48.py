# SPDX-License-Identifier: GPL-3.0-or-later
"""CW48: observe split markers after an accepted but unstable word."""
from array import array
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw39
import cw40
import cw45
import cw46
import cw45_audit as audit

FILES = cw46.FILES + ('cw48.py', 'cw48_tail.inc')
SELECTED = (26138505, 'bd6b79703bd03855c8213fb6ec136c9d7f38d0b9f61e6809895ad68c6e27470b',
            '23d9821f6892f003373a86239f7b5f99543c4e2cb3de9d19979ef18b6b3e4d70')
FRESH = (26139005, 26139105)


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in [
            (source, cw40.cw29.cw08.FILES, cw40.cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw40.cw29.cw19.SHADOW),
            (base, cw46.FILES, {
                'main.cpp': '6e384fdef9bd082a2979766dda99ba2d02c47b07592405a4c1cf0dbd73531d74',
                'm110d/appd_rx.h': '9b8e8fe1176111526445fb7551ac9197098c0f787dc0f1156927ffa1b25620a7'})]:
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files), 'pin')
        for name, sha in hashes.items():
            check(digest(folder/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    inc = '#include "cw33_prefix.inc"'
    main = replace((base/'main.cpp').read_text(), inc, inc+'\n#include "cw48_tail.inc"')
    anchor = '    if (stable && !trial.eom) candidate = receiver.cw46_split(stock, test);'
    main = replace(main, anchor, anchor+'''
    AppDRx::Cw06Trial obs[2];
    const bool inspect = !stable && !candidate.eom && cw48_probe(receiver, stock, cw06_words);
    std::vector<Cw06Word> extra;
    if (inspect) {
        const auto count = cw06_words.size();
        receiver.cw23_views(stock, 2, obs);
        extra.assign(cw06_words.begin()+count, cw06_words.end());
        cw06_words.resize(count);
    }''')
    anchor = '    print(0, 0, candidate);'
    main = replace(main, anchor, anchor+r'''
    if (inspect) {
        std::printf("observe %ld %ld %d %d %zu\n", obs[0].decoded.end_sym, obs[1].decoded.end_sym,
                    int(obs[0].decoded.end_by_input), int(obs[1].decoded.end_by_input), extra.size());
        for (const auto& a : obs) print(a.hits, a.windows, a.decoded);
        for (const auto& x : extra)
            std::printf("%d %.12f %d %d %lld %lld %lld\n", x.arm, x.quality, x.alt, x.weak,
                        x.first, x.second, x.last);
    }''')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def check_end(x, a, b, flag_a, flag_b, message):
    check(0 < x == a == b and flag_a == flag_b == 0, 'timing or truncation')
    bits = ''.join(f'{byte:08b}' for byte in message+audit.MARKER+b'\0\0')
    marker = f'{0x4b65a5b2:032b}'
    check(len(message) == 14 and bits.find(marker) == bits.rfind(marker) == 112, 'alternate end')


def observe(raw, records, message):
    require = raw[6].split()
    check(require[0] == 'observe' and require[-1] == '8' and len(require) == 6, 'observations')
    check(raw[1] == raw[2] == raw[5] and raw[3] == 'prefix 0', 'observation scope')
    t = raw[4].split()
    check(t[0] == 'ends' and t[1] == t[4] and t[5] == t[8] == '1', 'native input end')
    check_end(int(t[1]), *map(int, require[1:5]), message)
    mask, run, active, _, _ = cw18.evidence(records)
    check(mask.bit_count() >= 2 and run >= 8 and active, 'global activity')
    words = raw[21:]
    data = bytes.fromhex(raw[1].split()[17])
    check(len(data) == 20 and data[:10] == message[:10] and data[14] != 75 and
          data[15:] == audit.MARKER[1:]+b'\0\0' and len(words) == 4, 'tail')
    for j, w in enumerate(words):
        arm, quality, alt, weak, f, s, v = w.split()
        check(arm == '0' and int(v) == int.from_bytes(data[5*j:5*j+5], 'big'), 'native bytes')
        if j == 2:
            check(float(quality) >= .25 and alt == '1' and weak == '0' and f != s, 'dispute')
        else:
            check(f == s == v, 'unaffected words')
    for i in range(2):
        view = raw[7+i].split()
        hits, size = map(int, view[:2])
        check(size == 40 >> i and size >= hits >= size//2 and view[4:13] ==
              '1 0 1 7 17 1 1 112 4'.split() and bytes.fromhex(view[17]) == message, 'local end')
        stages = raw[9+4*i:13+4*i]
        check(all(w.split()[0] == str(i+1) for w in stages), 'arm')
        audit.check_words([tuple(map(int, w.split()[-3:])) for w in stages], message)
    return raw[:6]+raw[17:]


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    roster = [(SELECTED[0], 'combined')]+[(n, m) for n in FRESH for m in cw46.MODES]
    check({f.name for f in out.iterdir()} <= {f'{n}-{m}' for n, m in roster}, 'roster')
    totals = Counter()
    for n, m in roster:
        folder = out/f'{n}-{m}'
        selected = n == SELECTED[0]
        if not verify and not folder.exists():
            if m == 'partial':
                cw46.capture_partial(folder, build, key, n)
            else:
                cw39.capture(folder, build, key, n, m)
        stamp, index, mode, h, raw, records = json.loads((folder/'row.json').read_text())
        check((stamp, index, mode) == (key, n, m) and digest(folder/'wave') == h
              and h not in seen, 'receipt')
        seen.add(h)
        msg = bytes.fromhex(raw[0].split()[0])
        check(len(msg) == 14 and messages.setdefault(n, msg) == msg, 'identity')
        print(n, m, end=' ', flush=True)
        hit = raw[3].startswith('prefix ') and raw[6].startswith('observe ')
        if hit:
            check(m == 'combined', 'control activation')
            raw = observe(raw, records, msg)
            print('stable observation', raw[4], flush=True)
        pair, gain, t = cw46.score(n, m, h, raw, records)
        check(not hit or (pair == 'MM' and not gain), 'not a held miss')
        if selected:
            check(hit and (n, h, cw40.signature(raw[:4]+raw[6:], records)) == SELECTED,
                  'selected evidence')
            check(2*(t['scan_ns']+t['extra_ns']) <= t['base_ns'] and
                  0 < t['rss'] <= 65536, 'selected cost')
            print('selected', t['base_ns'], t['extra_ns']+t['scan_ns'], t['rss'])
            continue
        if m == 'dual':
            waves = {}
        if m in cw45.SIGNALS or m.startswith('null'):
            waves[m] = array('d', (folder/'wave').read_bytes())
        if m == 'partial':
            cw45.verify_samples(waves)
            check(array('d', (folder/'wave').read_bytes()) == waves['combined'][:26752], 'cut')
        if m in cw45.SIGNALS:
            totals[pair] += 1
        totals['observed'] += int(hit)
        totals['cw46'] += int(gain)
        totals['rss'] = max(totals['rss'], t['rss'])
        for label in ('records', 'base_ns', 'scan_ns', 'extra_ns', 'prevented'):
            totals[label] += t[label]
    print(dict(totals))
    check(len(seen) == 21 and len(set(messages.values())) == 3 and totals['records'] == 20
          and 2*(totals['scan_ns']+totals['extra_ns']) <= totals['base_ns']
          and 0 < totals['rss'] <= 65536, 'coverage or cost')
    return totals['observed'] > 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build args')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(),
                       sys.argv[1] == 'verify'):
            sys.exit(3)
