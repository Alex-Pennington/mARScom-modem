# SPDX-License-Identifier: GPL-3.0-or-later
"""Observe a sustained sweep after CW40 rejects word two."""
from array import array
from collections import Counter
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw51
import cw54
import json
import cw39
import cw40
import cw41

FILES = cw54.FILES + ('cw45_audit.py', 'cw51.py', 'cw55.py')
SELECTED = {
    26141404: ('a2794e133f5738bb1056b3a7b9121ca03d26a538d433a64cc9a49c27853c7e1f',
               '3004c48403ae985b22e9c19b0193f3898c52f474cba691866e59cf1b83ffe7f8'),
    26141504: ('1c756da084f477a4a33309f9ec2ea36282039f689ecb949961ea434407f20ca5',
               '567b24568eed3d1a9b76328035af35ca659d5b593f9d2b3ae095b4292969f99e'),
}
FRESH = (26141604, 26141704)
LABEL = '2-combined'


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
    # Copy the filter only. The original CW40 admission and retry stay intact.
    start = header.index('    void cw23_views(')
    end = header.index('    mutable bool cw28_active', start)
    method = header[start:end]
    method = replace(method, 'cw23_views(', 'cw55_views(')
    method = replace(method, 'word < 2', 'word != 1')
    check(method.count('start+5120') == 2, 'extent')
    method = method.replace('start+5120', 'start+10240')
    header = header[:end]+method+header[end:]
    main = (base/'main.cpp').read_text()
    receiver = main[main.index('    const auto begin = thread_ns();'):]
    main = replace(main, 'const int span = order == "10" ? 10240 : 5120;',
                   'const int span = 10240;')
    main = replace(main, 'const int j = 19072+i;', 'const int j = (order == "10" ? 13952 : 19072)+i;')
    check(main.endswith(receiver), 'receiver drift')
    anchor = '    auto trial = receiver.cw28_trial(stock, test);'
    main = replace(main, anchor, anchor+'''
    AppDRx::Cw06Trial wide[2];
    std::vector<Cw06Word> added;
    unsigned mask = 0;
    if (!stable && !trial.eom && !stock.eom && stock.acquired &&
        stock.payload_attempted && stock.wid.raw == 17 && stock.blocks_decoded == 1 &&
        stock.bytes.size() == 5 && cw06_words.size() == 2) {
        long long value = 0;
        for (unsigned char x : stock.bytes) value = (value << 8) | x;
        const auto first = cw06_words.front(), weak = cw06_words.back();
        auto observer = receiver;
        observer.cw02_frames = 0;
        if (!first.arm && first.first == value && first.second == value && first.last == value &&
            !weak.arm && weak.weak && weak.first >= 0 && weak.second >= 0 &&
            weak.first != weak.second && observer.cw02_confirm(stock)) {
            mask = observer.cw02_frames;
            const auto saved = cw06_words;
            const auto original_arm = cw06_arm;
            observer.cw55_views(stock, 1, wide);
            added.assign(cw06_words.begin()+saved.size(), cw06_words.end());
            cw06_words = saved;
            cw06_arm = original_arm;
        }
    }''')
    anchor = '    std::printf("prefix %d\\n", int(stable));'
    main = replace(main, anchor, r'''
    if (mask) {
        std::printf("second %u %ld %ld %ld %d %d %zu\n", mask, stock.end_sym,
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


def split(raw):
    positions = [j for j, row in enumerate(raw) if row.startswith('second ')]
    if not positions:
        return raw, []
    check(positions == [3] and len(raw[3].split()) == 8, 'observation location')
    count = int(raw[3].split()[-1])
    stop = 6+count
    check(0 <= count <= 8 and stop < len(raw) and raw[stop] == 'prefix 0', 'extent')
    return raw[:3]+raw[stop:], raw[3:stop]


def eligible(lines, truth):
    x = lines[1].split()
    if (len(lines) != 10 or lines[3] != 'prefix 0' or lines[1] != lines[2] or
            x[2] != '1' or x[4:13] != '1 0 1 7 17 1 0 -1 1'.split() or
            bytes.fromhex(x[17]) != truth[:5]):
        return False
    a, b = (row.split() for row in lines[8:])
    value = int.from_bytes(truth[:5], 'big')
    return (a[0] == b[0] == '0' and list(map(int,a[4:])) == [value]*3 and
            b[3] == '1' and min(map(int,b[4:6])) >= 0 and b[4] != b[5])


def observe(extra, truth):
    tag, mask, native, a, b, cut_a, cut_b, count = extra[0].split()
    check(tag == 'second' and 0 < int(mask) < 8 and int(mask).bit_count() >= 2
          and int(native) > 0, 'header')
    # Three further 1280-symbol words at four samples per symbol.
    expected = int(native)+3840
    print('observation', extra[0], flush=True)
    for i in (1,2):
        words = [s.split() for s in extra[3:] if s.startswith(str(i)+' ')]
        check(len(words) <= 4 and all(len(w) == 7 for w in words), 'word trace')
        frame = truth+cw51.audit.MARKER+b'\0'
        errors = []
        for j, row in enumerate(words):
            ref = int.from_bytes(frame[j*5:j*5+5], 'big')
            errors.append([(ref^v).bit_count() if v >= 0 else None for v in map(int,row[-3:])])
        print('view',i,extra[i].split()[:2],extra[i].split()[10:13],errors,flush=True)
    cw51.observe([f'adjacent {expected} {a} {b} {cut_a} {cut_b} {count}']+extra[1:], truth)


def controls(root, build):
    key = pin(build, cw54.FILES)
    check((build/'pin').read_text() == key, 'CW54 build')
    seen, messages = set(), {}
    for n in SELECTED:
        waves, start = {}, None
        for label in ('null','dual','nullcw','third','2-dip',LABEL):
            folder = root/f'{n}-{label}'
            stamp = json.loads((folder/'row.json').read_text())[0]
            h, lines, logs = cw39.receipt(folder,cw54.receipt_key(key,stamp,n,label),
                                          n,label,seen,messages)
            waves[label] = array('d',(folder/'wave').read_bytes())
            cw54.samples(waves,label)
            if label.startswith('null'):
                continue
            truth = messages[n]
            x = lines[1].split()
            info = x[2:10]+x[13:17]
            if start is None:
                start = info
            check(info == start and waves[label][:13952] == waves['dual'][:13952], 'prefix')
            if label == LABEL:
                check(eligible(lines,truth) and (h,cw40.signature(lines,logs)) == SELECTED[n], 'stop')
            else:
                check(bytes.fromhex(x[17])[:10] == truth[:10], 'control prefix')
                rows = [s.split() for s in lines[3:] if s.startswith('0 ') and len(s.split()) == 7]
                check(len(rows) >= 2, 'control trace')
                for j in range(2):
                    word = int.from_bytes(truth[5*j:5*j+5],'big')
                    check(list(map(int,rows[j][4:])) == [word]*3, 'control pass')
            print('matched', n, label)


def collect(out, build, verify):
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    seen, messages = set(), {}
    allowed = {f'{n}-{LABEL}' for n in SELECTED}
    passing = 0
    for n in (*SELECTED,*FRESH):
        selected = n in SELECTED
        if n == FRESH[0]:
            check(passing == 2, 'selected observation failed')
            allowed.update(f'{k}-{m}' for k in FRESH for m in cw54.MODES)
        waves, t = {}, Counter()
        for label in ((LABEL,) if selected else cw54.MODES):
            folder = out/f'{n}-{label}'
            if not verify and not folder.exists():
                cw54.capture(folder,build,key,n,label)
            h, raw, logs = cw39.receipt(folder,key,n,label,seen,messages)
            lines, extra = split(raw)
            truth = messages[n]
            if selected:
                check((h,cw40.signature(lines,logs)) == SELECTED[n] and eligible(lines,truth),
                      'selected drift')
            else:
                waves[label] = array('d',(folder/'wave').read_bytes())
                cw54.samples(waves,label)
            pair,_ = cw40.score(n,cw54.args(label)[0],h,lines,logs,False)
            _,cpu,shadow,rss,peak,use,_ = lines[0].split()
            scan = cw18.evidence(logs)[3]
            check(use == '0' and int(cpu)>0 and int(shadow)>=0 and 0<int(rss)<=int(peak)<=65536, 'cost')
            t.update(native=int(cpu), added=int(shadow)+scan)
            t['rss'] = max(t['rss'],int(peak))
            t[pair] += 1
            print(n,label,pair,dict(t),flush=True)
            if extra:
                check(label == LABEL and eligible(lines,truth) and pair == 'MM','unexpected observation')
                try:
                    observe(extra,truth)
                except ValueError as ex:
                    print('failed',str(ex),flush=True)
                    if not selected:
                        raise
                else:
                    passing += 1
        check(2*t['added'] <= t['native'], 'CPU')
        if n == max(SELECTED) and passing < 2:
            check({p.name for p in out.iterdir()} == allowed, 'early fresh input')
            return 3
    check({p.name for p in out.iterdir()} == allowed and len(seen) == 24, 'coverage')
    return 0 if passing > 2 else 3


if __name__ == '__main__':
    action = sys.argv[1]
    paths = [Path(v).resolve() for v in sys.argv[2:]]
    check(all(not p.is_relative_to(ROOT) for p in paths), 'external only')
    if action == 'build':
        build(*paths)
    elif action == 'controls':
        controls(*paths)
    else:
        check(action in ('run','verify'), 'action')
        sys.exit(collect(*paths, action == 'verify'))
