# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe two contiguous words only after the unchanged CW40 veto."""
from array import array
from collections import Counter
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw30
import cw37
import cw39
import cw40
import cw41
import cw45_audit as audit

FILES = cw40.FILES + ('cw41.py', 'cw45_audit.py', 'cw51.py')
HOLD = 26136604
FRESH = (26140804, 26140904)


def build(out, base, observer, source):
    check(not out.exists() and not out.is_relative_to(ROOT), 'external build')
    for folder, files, hashes in [
            (source, cw40.cw29.cw08.FILES, cw40.cw29.cw23.cw15.OBSERVER),
            (observer, cw18.FILES, cw40.cw29.cw19.SHADOW),
            (base, cw40.FILES, {'main.cpp': cw41.SOURCE, 'm110d/appd_rx.h': cw41.HEADER})]:
        check(not folder.is_relative_to(ROOT) and (folder/'pin').read_text() == pin(folder, files), 'pin')
        for name, sha in hashes.items():
            check(digest(folder/name) == sha, name)
    for path, sha in PINS.items():
        def git(*args):
            return subprocess.check_output(['git', '-C', ROOT, *args], text=True).strip()
        check(git('rev-parse', 'HEAD:'+path) == sha and not git('status', '--porcelain', '--', path), path)
    rx = 'm110d/appd_rx.h'
    header = (base/rx).read_text()
    # Add a separate copy with the filter window extended by one preceding word.
    start = header.index('    void cw23_views(')
    end = header.index('    mutable bool cw28_active', start)
    method = header[start:end]
    method = replace(method, 'cw23_views(', 'cw51_views(')
    method = replace(method, '5120u*word', '5120u*(word-1)')
    check(method.count('start+5120') == 2, 'window')
    method = method.replace('start+5120', 'start+10240')
    header = header[:end]+method+header[end:]
    main = (base/'main.cpp').read_text()
    anchor = '    cw06_words = original;'
    main = replace(main, anchor, anchor+'''
    AppDRx::Cw06Trial wide[2];
    std::vector<Cw06Word> added;
    if (!trial.eom) {
        receiver.cw51_views(stock, word, wide);
        added.assign(cw06_words.begin()+original.size(), cw06_words.end());
        cw06_words = original;
    }''')
    anchor = '    std::printf("local %d\\n", word);'
    main = replace(main, anchor, r'''
    if (!trial.eom) {
        std::printf("adjacent %ld %ld %ld %d %d %zu\n", stock.end_sym,
                    wide[0].decoded.end_sym, wide[1].decoded.end_sym,
                    int(wide[0].decoded.end_by_input), int(wide[1].decoded.end_by_input),
                    added.size());
        for (const auto& a : wide) print(a.hits, a.windows, a.decoded);
        for (const auto& x : added)
            std::printf("%d %.12f %d %d %lld %lld %lld\n", x.arm, x.quality, x.alt, x.weak,
                        x.first, x.second, x.last);
    }
'''+anchor)
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    (out/rx).write_text(header)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def split(lines):
    pos = [i for i,s in enumerate(lines) if s.startswith('adjacent ')]
    if not pos:
        return lines, []
    check(len(pos) == 1, 'duplicate')
    i = pos[0]
    j = i+3+int(lines[i].split()[-1])
    check(j < len(lines) and lines[j] == 'local 2', 'wrong scope')
    return lines[:i]+lines[j:], lines[i:j]


def errors(row, msg):
    check(row.split()[4:13] == '1 0 1 7 17 1 1 120 4'.split(), 'wrong end')
    data = bytes.fromhex(row.split()[17])
    check(len(data) == len(msg) == 15, 'extent')
    return [sum((x^y).bit_count() for x,y in zip(data[j:j+5],msg[j:j+5]))
            for j in range(0,15,5)]


def observe(rows, msg):
    _, native, a, b, flag_a, flag_b, count = rows[0].split()
    check(len(rows) == 11 and count == '8' and int(native) > 0 and native == a == b
          and flag_a == flag_b == '0', 'timing')
    for i in range(2):
        hits, total = map(int, rows[1+i].split()[:2])
        check(total == 80 >> i and total >= hits >= total//2, 'activity')
        check(errors(rows[1+i],msg) == [0,0,0], 'wrong observation')
        words = rows[3+i*4:7+i*4]
        check(all(s.split()[0] == str(i+1) for s in words), 'arm')
        audit.check_words([tuple(map(int,s.split()[-3:])) for s in words], msg)


def selected(n, m, h, lines, logs, msg):
    check((n,m) == (HOLD,'third'), 'selected only')
    i = lines.index('local 2')
    bad = errors(lines[1],msg)
    local = [errors(s,msg) for s in lines[i+1:i+3]]
    check(bad == [0,26,5] and local == [[0,26,0]]*2, 'hold drift')
    check(all(s.split()[-1][:20] == lines[1].split()[-1][:20] for s in lines[i+1:i+3]),
          'prefix drift')
    check(all(errors(s,msg) == [0,0,0] for s in lines[3:5]), 'global drift')
    check(lines[2].split()[10:12] == ['0','-1'] and lines[2].split()[17] == '-', 'veto')
    print('native / local', bad, local, 'held', flush=True)
    try:
        cw40.score(n,m,h,lines,logs,False)
    except ValueError as exc:
        if str(exc) != 'unsafe observation':
            raise
    else:
        raise ValueError('missing CW40 hold')


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'drift')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    groups = [[(HOLD,'third')], [(n,m) for n in FRESH for m in cw30.MODES]]
    check({p.name for p in out.iterdir()} <= {f'{n}-{m}' for group in groups for n,m in group},
          'roster')
    for group, roster in enumerate(groups):
        t, waves = Counter(), {}
        for n,m in roster:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                cw39.capture(folder, build, key, n, m)
            h, raw, logs = cw39.receipt(folder, key, n, m, seen, messages)
            print(n, m, flush=True)
            lines, extra = split(raw)
            _, cpu, shadow, rss, peak, use, _ = lines[0].split()
            tag, scan = logs[-1].split()
            check(tag == 'scan' and use == '0' and int(cpu)>0 and int(shadow)>=0 and int(scan)>0
                  and 0 < int(rss) <= int(peak) <= 65536, 'cost')
            t['base'] += int(cpu)
            t['added'] += int(shadow)+int(scan)
            t['rss'] = max(t['rss'], int(peak))
            if not group:
                selected(n,m,h,lines,logs,messages[n])
                pair = 'WM'
            else:
                pair,_ = cw40.score(n,m,h,lines,logs,False)
                if m in cw39.SIGNALS+cw39.NOISE:
                    waves.setdefault(n,{})[m] = array('d',(folder/'wave').read_bytes())
            t[pair] += 1
            check(bool(extra) == (pair == 'WM'), 'veto scope')
            if extra:
                print(extra[0], [r.split()[:2] for r in extra[1:3]], flush=True)
                observe(extra, messages[n])
                t['complete'] += 1
        for v in waves.values():
            cw37.verify_inputs(v)
        print('group', group, dict(t), flush=True)
        check(2*t['added'] <= t['base'], 'overhead')
    check(len(seen) == 25, 'coverage')
    return t['complete'] > 0


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'usage')
        build(*(Path(v).resolve() for v in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run','verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),sys.argv[1]=='verify'):
            sys.exit(3)
