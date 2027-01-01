# SPDX-License-Identifier: GPL-3.0-or-later
"""Shift only the signal dip under the same two-word sweep."""
from array import array
from collections import Counter
from pathlib import Path
import json
import math
import os
from tempfile import TemporaryDirectory
import subprocess
import sys

from cw01_stock import ROOT, HERE, PINS, check
from cw02 import digest, pin, replace
import cw18
import cw05
import cw06
import cw39
import cw40
import cw41

FILES = cw40.FILES + ('cw41.py','cw54.py')
FRESH = (26141404,26141504)
COMMON = ('clean','other','cut','null','dual','nullcw','third')
MOVED = ('dip','combined')
MODES = COMMON + tuple(f'{j}-{m}' for j in (3,2) for m in MOVED)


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
    main = (base/'main.cpp').read_text()
    receiver = main[main.index('    const auto begin = thread_ns();'):]
    main = replace(main, 'const int span = order == "10" ? 10240 : 5120;',
                   'const int span = 10240;')
    main = replace(main, 'const int j = 19072+i;', 'const int j = (order == "10" ? 13952 : 19072)+i;')
    check(main.endswith(receiver), 'receiver drift')
    out.mkdir(mode=0o700)
    (out/'main.cpp').write_text(main)
    tree = ROOT/'third_party/m110-modem/src'
    subprocess.run(['g++','-O2','-ffp-contract=off','-std=c++17','-static','-pthread',
                    '-I'+str(base),'-I'+str(observer),'-I'+str(source),'-I'+str(tree),'-I'+str(HERE),
                    out/'main.cpp','-o',out/'pair'], check=True, timeout=65)
    (out/'pin').write_text(pin(out, FILES))


def args(label):
    check(label in MODES, 'label')
    return label.split('-')[-1], '10' if label.startswith('2-') else '01'


def capture(folder, build, key, n, label):
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp)/'complete'
        stage.mkdir()
        wave = stage/'wave'
        p = subprocess.run([build/'pair',str(n),*args(label),wave],
                           check=True, text=True, capture_output=True, timeout=20)
        data = [key,n,label,digest(wave),p.stdout.splitlines(),p.stderr.splitlines()]
        (stage/'row.json').write_text(json.dumps(data))
        os.rename(stage,folder)


def samples(waves, label):
    y = waves[label]
    size = {'cut':24192,'other':23232}.get(label,31232)
    check(len(y) == size and all(map(math.isfinite,y)), 'samples')
    if label in COMMON[:5]:
        return
    z = waves['null']
    pulse = waves['nullcw']
    if label == 'nullcw':
        check(z[:13952] == pulse[:13952] and z[24192:] == pulse[24192:] and
              all(z[j:j+5120] != pulse[j:j+5120] for j in (13952,19072)), 'sweep interval')
        return
    a = waves['dual']
    dip = label != 'third'
    start = 13952 if label.startswith('2-') else 19072
    ref = a if label.endswith('dip') else waves.get('third',a)
    if dip:
        check(y[:start] == ref[:start] and y[start+5120:] == ref[start+5120:], 'outside dip')
    else:
        check(y[:13952] == a[:13952] and y[24192:] == a[24192:], 'outside sweep')
    for i in range(13952,24192):
        k = i-start
        delta = 0. if label.endswith('dip') else pulse[i]-z[i]
        if dip and 0 <= k < 5120:
            delta += (10**(-.4)-1)*min(1.,k/96.,(5119-k)/96.)*(a[i]-z[i])
        check(abs(y[i]-a[i]-delta) < 1.e-12, 'stress mismatch')


def flag(lines, logs):
    # No waveform labels or expected payload are passed to the decision.
    mask, longest, active, _, _ = cw18.evidence(logs)
    x = cw05.parse(lines[0])
    if (not cw05.target(x) or not x.eom or x.end != 120 or len(x.got) != 15
            or mask.bit_count() < 2 or longest < 8 or not active):
        return None
    a,b = [cw06.alternative(row)[2] for row in lines[1:3]]
    if (not a.eom or not b.eom or a.end != x.end or b.end != x.end or
            a.got != b.got or len(a.got) != 15 or a.got == x.got or
            a.got[:5]+a.got[10:] != x.got[:5]+x.got[10:]):
        return None
    for arm,view in enumerate((x,a,b)):
        words = [s.split()[-3:] for s in lines[3:] if s.startswith(str(arm)+' ')]
        if len(words) < 2:
            return None
        values = list(map(int,words[1]))
        if min(values) < 0 or values[-1] != int.from_bytes(view.got[5:10],'big'):
            return None
        if (arm == 0 and values[0] == values[1]) or (arm != 0 and len(set(values)) != 1):
            return None
    return a.got


def bit_errors(data, truth):
    check(len(data) == len(truth) == 15, 'length')
    return [sum((a^b).bit_count() for a,b in zip(data[i:i+5],truth[i:i+5]))
            for i in (0,5,10)]


def isolated(rows,errors,hit):
    return (hit and len(errors) == 3 and errors[0] == errors[2] == 0 and errors[1] > 0
            and rows.get('2-combined') == 'WW' and len(rows) == 6
            and all(v in ('EE','WM') for k,v in rows.items() if k != '2-combined'))


def receipt_key(key, saved, seed, label):
    if key == saved:
        return key
    # Same executable and dependencies before the scorer-only correction.
    prior = key.rsplit(' ',1)[0]+' bed66ab2e3943c2e40adcfe4c7a2cfb476fd30ef451cbded09e1c1d6d4e8d5e4'
    check(saved == prior and (seed == FRESH[0] or
          (seed == FRESH[1] and label in COMMON)), 'earlier score scope')
    return prior


def collect(out, build, verify):
    check(not out.is_relative_to(ROOT) and not build.is_relative_to(ROOT), 'external only')
    key = pin(build, FILES)
    check((build/'pin').read_text() == key, 'pin')
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    check({x.name for x in out.iterdir()} <= {f'{n}-{m}' for n in FRESH for m in MODES},'roster')
    seen, messages = set(), {}
    for n in FRESH:
        waves, rows, totals = {}, {}, Counter()
        for label in MODES:
            folder = out/f'{n}-{label}'
            if not verify and not folder.exists():
                capture(folder,build,key,n,label)
            stamp = json.loads((folder/'row.json').read_text())[0]
            saved = receipt_key(key,stamp,n,label)
            h, lines, logs = cw39.receipt(folder,saved,n,label,seen,messages)
            print(n,label,flush=True)
            waves[label] = array('d',(folder/'wave').read_bytes())
            samples(waves,label)
            m = args(label)[0]
            truth = messages[n]
            base, trial = map(cw05.parse,lines[1:3])
            _,cpu,shadow,rss,peak,use,_ = lines[0].split()
            scan = cw18.evidence(logs)[3]
            check(use == '0' and int(cpu)>0 and int(shadow)>=0 and 0<int(rss)<=int(peak)<=65536, 'cost')
            totals['native'] += int(cpu)
            totals['added'] += int(shadow)+scan
            totals['rss'] = max(totals['rss'],int(peak))
            if m in cw39.SIGNALS:
                pair = cw05.classify(base,truth)+cw05.classify(trial,truth)
                rows[label] = pair
                totals[pair] += 1
                errors = bit_errors(base.got,truth) if len(base.got) == 15 else []
                print('paired',pair,base.end,base.blocks,errors,dict(totals),flush=True)
                hit = None
                if base.eom and trial.eom:
                    i = next(j for j,z in enumerate(lines) if z.startswith('local '))
                    hit = flag([lines[1]]+lines[3:i],logs)
                    check(hit is None or (pair == 'WW' and hit == truth), 'false conflict')
                    print('conflict',hit is not None,flush=True)
                if pair == 'WW':
                    check(base == trial and cw05.target(base) and base.raw == 17 and
                          base.end == 120 and base.blocks == 4 and errors, 'other wrong')
                    cw40.cw29.assess(n,m,lines,logs,h,False)
                    print('isolated',isolated(rows,errors,hit is not None),flush=True)
                    raise ValueError('shared wrong at correct end')
            checked,_ = cw40.score(n,m,h,lines,logs,False)
            check(checked == rows.get(label,'control'), 'transition')
        print('seed',n,rows,dict(totals),flush=True)
        check(2*totals['added'] <= totals['native'] and len(rows) == 6,'cost or coverage')
    check(len(seen) == len(MODES)*len(FRESH), 'unique inputs')


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'usage')
        build(*(Path(v).resolve() for v in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run','verify'), 'usage')
        collect(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),sys.argv[1]=='verify')
        sys.exit(3)
