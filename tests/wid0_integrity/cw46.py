# SPDX-License-Identifier: GPL-3.0-or-later
"""CW46: offline complete split-marker evidence after CW40 abstains."""
from array import array
from collections import Counter
import json
import os
from tempfile import TemporaryDirectory
from pathlib import Path
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw39
import cw40
import cw41
import cw45
import cw45_audit as audit

FILES = cw45.FILES + ('cw46.py', 'cw46_split.inc', 'cw45_audit.py')
GROUPS = (cw45.SEEDS, (26138404, 26138504), (26138604, 26138704))
MODES = (*cw45.MODES, 'partial')
SELECTED = {
    26138204: ('436a89dff0389c574b323060d023b28de553f45e98d6a9d17d6d3b389df41117',
               '6b6de7a1a56607a7a1cdd0b32d4df225431e3c8751fcc6bd12d081d8f88e48b4'),
    26138205: ('419365a80d61406dac8c1efcd7345bc0687381c0fc2064ff5ec7d0ec9f1ca715',
               'a88869e923d7b5888905b574994302eeb99a3bd00e6d7dafd34ede7d5cc0416e'),
    26138304: ('1d8893d0a371781cf82b40a34d180ac836e965fbf86b0ace78d1618d0c9646ca',
               '05f06b38969b828eea1981ad9ae690feef32fab23d0266d9237612f76b95aa58'),
    26138305: ('66702a79ffd3939161ce92a8ef59c209acc56b4267b1b37acdda1c5e352d1ead',
               '2cc5007767ee30f051980b100995e492126ef9dd2a6f529030bd1dd376862e87'),
}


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
    # Pair two lengths on one draw. Only fixture truth generation uses the low bit.
    main = (base/'main.cpp').read_text()
    main = replace(main, 'const int seed = std::stoi(argv[1]);',
                   'const int seed = std::stoi(argv[1]) & ~1;')
    main = replace(main, '15-(seed&1)', '15-(std::stoi(argv[1])&1)')
    main = replace(main, 'const std::string mode = argv[2],',
                   'const bool partial = std::string(argv[2]) == "partial";\n'
                   '    const std::string mode = partial ? "combined" : argv[2],')
    main = replace(main, '        FILE* f =', '        if (partial) audio.resize(26752);\n        FILE* f =')
    call = '    auto trial = receiver.cw28_trial(stock, test);'
    main = replace(main, call, call+'''
    auto candidate = trial;
    if (stable && !trial.eom) candidate = receiver.cw46_split(stock, test);''')
    tag = '    std::printf("prefix %d\\n", int(stable));'
    main = replace(main, tag, tag+'''
    std::printf("ends %ld %ld %ld %ld %d %d %d %d\\n", stock.end_sym,
                test[0].decoded.end_sym, test[1].decoded.end_sym, candidate.end_sym,
                int(stock.end_by_input), int(test[0].decoded.end_by_input),
                int(test[1].decoded.end_by_input), int(candidate.end_by_input));
    print(0, 0, candidate);''')
    out.mkdir(mode=0o700)
    (out/'m110d').mkdir()
    rx = 'm110d/appd_rx.h'
    anchor = '    void cw21_views('
    (out/rx).write_text(replace((base/rx).read_text(), anchor,
                                '#include "cw46_split.inc"\n'+anchor))
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++', '-O2', '-ffp-contract=off', '-std=c++17', '-static', '-pthread',
                    '-I'+str(out), '-I'+str(base), '-I'+str(observer), '-I'+str(source), '-I'+str(tree), '-I'+str(HERE),
                    out/'main.cpp', '-o', out/'pair'], check=True, timeout=70)
    (out/'pin').write_text(pin(out, FILES))


def timing(line):
    label, *values = line.split()
    x, a, b, c, *flags = map(int, values)
    check(label == 'ends' and 0 <= x < a == b == c and flags == [0]*4, 'timing')
    return x, a


def score(n, m, h, raw, records, selected=False):
    prefix = raw[3].startswith('prefix ')
    lines = raw[:4]+raw[6:] if prefix else raw
    candidate = raw[5] if prefix else raw[2]
    if selected:
        check((h, cw40.signature(lines, records)) == SELECTED[n], 'CW45 input or native drift')
    # The additional truncation retains the interference, so run the stressed
    # checks and explicitly require silence, including the local observations.
    pair, t = cw40.score(n, 'combined' if m == 'partial' else m, h, lines, records, False)
    if m == 'partial':
        check(pair == 'MM' and lines[1] == lines[2] and prefix and
              all(row.split()[10:12] == ['0', '-1'] for row in lines[4:8]), 'partial end')
    gain = candidate != lines[2]
    truth = bytes.fromhex(lines[0].split()[0])
    if gain:
        check(prefix and m == 'combined' and pair == 'MM' and lines[1] == lines[2]
              and len(truth) == 14 and len(lines) == 19, 'unexpected release')
        start, end = timing(raw[4])
        audit.inspect_combined(lines, records, truth)
        mask, run, active, _, _ = cw18.evidence(records)
        check(mask.bit_count() >= 2 and run >= 8 and active, 'support')
        expected = lines[1].split()
        expected[10:13] = ['1', '112', '4']
        expected[17] = truth.hex()
        check(candidate.split() == expected and audit.state(expected, truth) == 'E', 'wrong split')
        print('split', start, end, flush=True)
    if selected:
        check(pair == ('MM' if n % 2 else 'ME'), 'selected baseline')
        if not n % 2:
            check(not gain, 'aligned drift')
            timing(raw[4])
    return pair, gain, t


def capture_partial(folder, build, key, n):
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'row'
        stage.mkdir()
        wave = stage/'wave'
        p = subprocess.run([build/'pair', str(n), 'partial', '10', wave], check=True,
                           text=True, capture_output=True, timeout=20)
        row = [key, n, 'partial', digest(wave), p.stdout.splitlines(), p.stderr.splitlines()]
        (stage/'row.json').write_text(json.dumps(row))
        os.rename(stage, folder)


def collect(out, build, group, verify):
    check(group in range(3) and not out.is_relative_to(ROOT) and
          not build.is_relative_to(ROOT), 'scope')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'build drift')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    expected = {f'{seed+i}-{m}' for g in range(group+1) for seed in GROUPS[g]
                for i in range(2) for m in (MODES if g else ('combined',))}
    check({p.name for p in out.iterdir()} <= expected, 'unexpected input')
    seen, messages = set(), {}
    for g in range(group+1):
        sums = Counter()
        for seed in GROUPS[g]:
            waves = [{}, {}]
            for m in (MODES if g else ('combined',)):
                for i in range(2):
                    n = seed+i
                    folder = out/f'{n}-{m}'
                    if not verify and g == group and not folder.exists():
                        if m == 'partial':
                            capture_partial(folder, build, key, n)
                        else:
                            cw39.capture(folder, build, key, n, m)
                    stamp, index, mode, h, raw, records = json.loads((folder/'row.json').read_text())
                    check((stamp, index, mode) == (key, n, m) and digest(folder/'wave') == h
                          and h not in seen, 'receipt')
                    seen.add(h)
                    truth = bytes.fromhex(raw[0].split()[0])
                    check(len(truth) == 15-i and messages.setdefault(n, truth) == truth
                          and (not i or truth == messages[seed][:-1]), 'message')
                    if m in cw45.SIGNALS or m.startswith('null') or m == 'partial':
                        samples = array('d', (folder/'wave').read_bytes())
                        if m == 'partial':
                            check(samples == waves[i]['combined'][:26752], 'cut waveform')
                        else:
                            waves[i][m] = samples
                    print(n, m, end=' ', flush=True)
                    pair, gain, t = score(n, m, h, raw, records, not g)
                    if m in cw45.SIGNALS:
                        sums[str(120-8*i)+'_'+pair] += 1
                    sums['added'] += int(gain)
                    sums['rss'] = max(sums['rss'], t['rss'])
                    for name in ('records', 'base_ns', 'scan_ns', 'extra_ns', 'prevented'):
                        sums[name] += t[name]
            if g:
                for w in waves:
                    cw45.verify_samples(w)
                print('scale', cw45.common(waves[0]['null'], waves[1]['null'],
                                          messages[seed], messages[seed+1]))
        print('group', g, dict(sums), flush=True)
        check(sums['records'] == (40 if g else 4) and
              len({v[:14] for v in messages.values()}) == 2*(g+1) and
              0 <= 2*(sums['scan_ns']+sums['extra_ns']) <= sums['base_ns']
              and 0 < sums['rss'] <= 65536, 'coverage or cost')
        if sums['added'] < (1 if g else 2):
            return False
    check(len(seen) == len(expected), 'missing')
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'build args')
        build(*(Path(p).resolve() for p in sys.argv[2:]))
    else:
        check(len(sys.argv) == 5 and sys.argv[1] in ('run', 'verify'), 'usage')
        if not collect(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), int(sys.argv[4]),
                       sys.argv[1] == 'verify'):
            sys.exit(3)
