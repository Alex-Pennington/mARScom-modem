# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint sweep observations behind an unchanged CW40 miss."""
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

FILES = cw40.FILES + ('cw41.py', 'cw45_audit.py', 'cw52_predict.inc', 'cw52.py')
SELECTED = 26140904
FRESH = (26141004, 26141104)
WAVE = '4a8506b8e054adb0797c6e0b9035b0063008b629675a83e7052817384682c2ca'
TRACE = 'de7de4467824bba775182df542a5ad962ce0f5ff55a46445e696500e992ad4a8'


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
    anchor = '    void cw21_views('
    header = replace(header, anchor, (HERE/'cw52_predict.inc').read_text()+'\n'+anchor)
    main = (base/'main.cpp').read_text()
    anchor = '    auto trial = receiver.cw28_trial(stock, test);'
    main = replace(main, anchor, anchor+'''
    AppDRx::Cw06Trial pred[2];
    AppDRx::Cw52Track fit[2];
    std::vector<Cw06Word> extra;
    bool projected = false, full = false;
    const bool inspect = stable && !trial.eom && receiver.cw52_eligible(stock,test);
    if (inspect) {
        const auto saved = cw06_words;
        cw06_words.resize(3);
        projected = receiver.cw52_predict(stock,pred,fit);
        full = projected && receiver.cw28_trial(stock,pred).eom;
        extra.assign(cw06_words.begin()+3, cw06_words.end());
        cw06_words = saved;
    }''')
    anchor = '    std::printf("prefix %d\\n", int(stable));'
    main = replace(main, anchor, r'''
    if (inspect) {
        std::printf("prediction %d %d %ld %ld %ld %d %d %zu\n", int(projected), int(full),
                    test[0].decoded.end_sym, pred[0].decoded.end_sym, pred[1].decoded.end_sym,
                    int(pred[0].decoded.end_by_input), int(pred[1].decoded.end_by_input), extra.size());
        for (const auto& t : fit)
            std::printf("track %.12f %.12f %.12f\n", t.hz, t.slope, t.fraction);
        for (const auto& a : pred) print(a.hits, a.windows, a.decoded);
        for (const auto& x : extra)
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


def split(raw):
    pos = [i for i,s in enumerate(raw) if s.startswith('prediction ')]
    if not pos:
        return raw, []
    check(pos == [3] and len(raw[3].split()) == 9, 'prediction header')
    count = int(raw[3].split()[-1])
    check(0 <= count <= 8 and raw[8+count] == 'prefix 1', 'length or prefix')
    return raw[:3]+raw[8+count:], raw[3:8+count]


def trigger(lines, logs):
    if lines[3] != 'prefix 1' or lines[1] != lines[2]:
        return []
    mask, longest, active, _, _ = cw18.evidence(logs)
    if mask.bit_count() < 2 or not active or longest < 8:
        return []
    x = lines[1].split()
    if x[10:13] != ['0','-1','2'] or len(x[17]) != 20:
        return []
    native = [s.split() for s in lines[8:] if s.startswith('0 ')]
    if len(native) != 3 or native[2][3] != '1' or native[2][4] == native[2][5]:
        return []
    errors = []
    for i in range(2):
        a = lines[4+i].split()
        hit, total = map(int, a[:2])
        words = [s.split() for s in lines[8:] if s.startswith(str(i+1)+' ')]
        if (total != 40 >> i or 2*hit < total or len(words) != 4 or
                a[8:13] != ['17','1','1','120','4'] or len(a[17]) != 30 or
                not a[17].startswith(x[17]) or a[17] != lines[4].split()[17]):
            return []
        value = int(a[17][-10:],16)
        first,second,last = map(int,words[2][-3:])
        if first < 0 or second != value or last != value:
            return []
        errors.append((first^value).bit_count())
    return errors if any(errors) else []


def consistent(rows):
    check(len(rows) == 2, 'two tracks')
    tracks = []
    for row in rows:
        label,hz,slope,fraction = row.split()
        f,d,q = float(hz),float(slope),float(fraction)
        check(label == 'track' and abs(f) <= 1200 and (f*8192/9600).is_integer()
              and abs(d) <= 128 and d % 4 == 0 and 0 <= q <= 1.000000000001, 'fit')
        tracks.append((f,d,q))
    if min(q for f,d,q in tracks) < .25:
        return False
    for j in (5120,10239):
        a,b = [f+d*(j/9600.) for f,d,q in tracks]
        if max(abs(a),abs(b)) > 1200 or abs(a-b) > 9.375:
            return False
    return True


def observe(rows, truth):
    projected, passed, end, a, b, cut_a, cut_b, count = map(int, rows[0].split()[1:])
    check(projected == int(consistent(rows[1:3])), 'support mismatch')
    if not projected:
        check(not passed and count == 0 and len(rows) == 5 and
              all(s.split()[:2] == ['0','0'] and s.split()[10] == '0'
                  for s in rows[3:]), 'unsupported observation')
        return False
    check(len(rows) == 13 and count == 8 and end > 0 and a == b == end
          and cut_a == cut_b == 0, 'extent')
    success = True
    for i in range(2):
        v = rows[3+i].split()
        hit, total = map(int,v[:2])
        check(total == 40 >> i and total >= hit >= total//2, 'projection support')
        check(v[4:13] == '1 0 1 7 17 1 1 120 4'.split() and
              len(truth) == 15 and v[17] == truth.hex(), 'unsafe prediction')
        words = [s.split() for s in rows[5+4*i:9+4*i]]
        check(all(w[0] == str(i+1) for w in words), 'observation arm')
        stages = [tuple(map(int,w[-3:])) for w in words]
        target = int.from_bytes(truth[-5:], 'big')
        errors = [(x^target).bit_count() for x in stages[2]]
        print('projection',i,hit,total,errors, flush=True)
        success &= not any(errors)
        # Also require all accepted words and the entire marker to stay exact.
        expected = (truth+audit.MARKER).ljust(20, b'\0')
        for j in (0,1,3):
            word = int.from_bytes(expected[5*j:5*j+5], 'big')
            check(stages[j] == (word,)*3, 'prefix or marker drift')
        check(stages[2][-1] == target, 'word trace disagrees with output')
    check(passed == int(success), 'retry decision')
    return success


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'drift')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    groups = [[(SELECTED,'combined')], [(n,m) for n in FRESH for m in cw30.MODES]]
    check({p.name for p in out.iterdir()} <= {f'{n}-{m}' for g in groups for n,m in g},
          'roster')
    for group, roster in enumerate(groups):
        t, waves = Counter(), {}
        for n,m in roster:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                cw39.capture(folder, build, key, n, m)
            h, raw, logs = cw39.receipt(folder, key, n, m, seen, messages)
            print(n,m,flush=True)
            lines, extra = split(raw)
            _, cpu, shadow, rss, peak, use, _ = lines[0].split()
            tag, scan = logs[-1].split()
            check(tag == 'scan' and use == '0' and int(cpu)>0 and int(shadow)>=0 and int(scan)>0
                  and 0 < int(rss) <= int(peak) <= 65536, 'cost')
            t['base'] += int(cpu)
            t['added'] += int(shadow)+int(scan)
            t['rss'] = max(t['rss'], int(peak))
            pair,_ = cw40.score(n,m,h,lines,logs,False)
            errors = trigger(lines,logs)
            check(bool(extra) == bool(errors), 'scope')
            if not group:
                check(h == WAVE and cw40.signature(lines,logs) == TRACE and
                      errors == [10,13] and pair == 'MM', 'selected drift')
            elif m in cw39.SIGNALS+cw39.NOISE:
                waves.setdefault(n,{})[m] = array('d',(folder/'wave').read_bytes())
            t[pair] += 1
            if extra:
                check(pair == 'MM' and m in cw39.SIGNALS, 'wrong route')
                print('first', errors, extra[:3], flush=True)
                t['inspected'] += 1
                if observe(extra,messages[n]):
                    t['complete'] += 1
                    t['combined'] += int(m == 'combined')
        for v in waves.values():
            cw37.verify_inputs(v)
        print('group', group, dict(t), flush=True)
        check(2*t['added'] <= t['base'], 'overhead')
        if not t['combined'] or t['inspected'] != t['complete']:
            return False
    check(len(seen) == 25, 'coverage')
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'usage')
        build(*(Path(v).resolve() for v in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run','verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),sys.argv[1]=='verify'):
            sys.exit(3)
