# SPDX-License-Identifier: GPL-3.0-or-later
"""Isolate the protected second word with translated, sample-matched stress."""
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
import cw39
import cw40
import cw41

FILES = cw40.FILES + ('cw41.py','cw53.py')
FRESH = (26141204,26141304)
COMMON = ('clean','other','cut','null','dual')
MOVED = ('nullcw','dip','third','combined')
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
                   'const int span = 5120;')
    main = replace(main, 'const int j = 19072+i;', 'const int j = (order == "10" ? 13952 : 19072)+i;')
    main = replace(main, 'audio[24192-span+i]', 'audio[(order == "10" ? 13952 : 19072)+i]')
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
    size = {'cut':24192, 'other':23232}.get(label,31232)
    check(len(y) == size and all(map(math.isfinite,y)), 'samples')
    if label in COMMON:
        return
    j,m = label.split('-')
    start = 13952 if j == '2' else 19072
    stop = start+5120
    z = waves['null']
    a = z if m == 'nullcw' else waves['dual']
    check(y[:start] == a[:start] and y[stop:] == a[stop:] and y != a, 'wrong window')
    for k in range(5120):
        i = start+k
        if m == 'nullcw':
            if j == '2':
                check(abs((y[i]-z[i])-(waves['3-nullcw'][19072+k]-z[19072+k])) < 1.e-12,
                      'translation')
            continue
        delta = 0.
        if m in ('dip','combined'):
            delta = (10**(-.4)-1)*min(1., k/96., (5119-k)/96.)*(a[i]-z[i])
        if m in ('third','combined'):
            delta += waves[j+'-nullcw'][i]-z[i]
        check(abs(y[i]-a[i]-delta) < 1.e-12, 'stress mismatch')


def bit_errors(data, truth):
    check(len(data) == len(truth) == 15, 'length')
    return [sum((a^b).bit_count() for a,b in zip(data[i:i+5],truth[i:i+5]))
            for i in (0,5,10)]


def isolated(rows, errors):
    return (len(errors) == 3 and errors[0] == errors[2] == 0 and errors[1] > 0
            and all(rows.get(k) == 'EE' for k in ('dual','2-dip','2-third'))
            and rows.get('3-combined') in ('EE','WM') and rows.get('2-combined') == 'WW')


# Only the first two saved controls predate the WID 1 length correction.
# Do not change those rows or allow different executable or source inputs.
EARLY = {
    (26141204,'clean'): 'bdb7ab7e94904b3258109980e577d584dc9ca35808a5aa6119fd46e794150dec',
    (26141204,'other'): 'a76e73cddcf50b992e1cc1d725fd46a55176240586291a62825c30969314fd88',
}
FIRST_DRIVER = '93b393c278107d6cdc05c00ce637313e19530780da252ef1548b12700fea47e2'


def receipt_key(saved,key,n,label,h):
    if saved == key:
        return key
    original = key.rsplit(' ',1)[0]+' '+FIRST_DRIVER
    check(saved == original and EARLY.get((n,label)) == h,'unexpected older receipt')
    return original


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
            data = json.loads((folder/'row.json').read_text())
            stamp = receipt_key(data[0],key,n,label,data[3])
            h, lines, logs = cw39.receipt(folder,stamp,n,label,seen,messages)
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
                if pair == 'WW':
                    check(base == trial and cw05.target(base) and base.raw == 17 and
                          base.end == 120 and base.blocks == 4 and errors, 'other wrong')
                    cw40.cw29.assess(n,m,lines,logs,h,False)
                    print('isolated',isolated(rows,errors),flush=True)
                    raise ValueError('shared wrong at correct end')
            checked,_ = cw40.score(n,m,h,lines,logs,False)
            check(checked == rows.get(label,'control'), 'transition')
        print('seed',n,rows,dict(totals),flush=True)
        check(2*totals['added'] <= totals['native'] and len(rows) == 7,'cost or coverage')
    check(len(seen) == len(MODES)*len(FRESH), 'unique inputs')


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        check(len(sys.argv) == 6, 'usage')
        build(*(Path(v).resolve() for v in sys.argv[2:]))
    else:
        check(len(sys.argv) == 4 and sys.argv[1] in ('run','verify'), 'usage')
        collect(Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve(),sys.argv[1]=='verify')
        sys.exit(3)
