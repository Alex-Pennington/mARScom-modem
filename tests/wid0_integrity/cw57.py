# SPDX-License-Identifier: GPL-3.0-or-later
"""Only compare recorded decisions. No path from this scorer to the modem."""
from array import array
from collections import Counter
from pathlib import Path
import sys

from cw01_stock import ROOT, check
from cw02 import pin, digest
import cw18
import cw39
import cw45
import cw46
import cw48
import cw50
import cw56

SELECTED = 26141904
WAVE = '4cb43f6283de906822a3b4779f41df3c67cf138480e9799beb78e33492ca65b8'
FRESH = (26142004,26142104)
FILES = cw56.FILES+('cw57.py',)


def agreement(native, views):
    if len(native)!=4 or len(views)!=4:
        return None
    first, middle, final = native[2]
    if first==middle or middle==final or not 0<=middle<2**40:
        return None
    expected = native.copy()
    expected[2] = (middle,)*3
    if (any(len(set(w))!=1 for w in expected) or
            any(words!=expected for words in views)):
        return None
    if expected[3][0] != 0x4b65a5b200:
        return None
    return b''.join(w[0].to_bytes(5,'big') for w in expected[:3])


def corroborate(raw, logs):
    # Cost, waveform labels and the known payload have been excluded.
    if len(raw)!=31 or raw[16]!='local 2':
        return None
    x,y = (s.split() for s in raw[:2])
    if (x[2]!='1' or x[4:13]!='1 0 1 7 17 1 1 120 4'.split()
            or y[10:12]!=['0','-1'] or y[17]!='-'):
        return None
    mask, length, both, _, _ = cw18.evidence(logs)
    if not both or length<8 or mask.bit_count()<2:
        return None
    global_rows, local_rows = raw[4:16],raw[19:]
    native = cw56.stages(global_rows,0)
    if native!=cw56.stages(local_rows,0) or len(native)!=4:
        return None
    q, alt, weak = global_rows[2].split()[1:4]
    if not (.25<=float(q)<.32 and alt=='1' and weak=='0'):
        return None
    views = [cw56.stages(rows,i) for rows in (global_rows,local_rows) for i in (1,2)]
    result = agreement(native,views)
    if result is None or x[17]!=(result[:10]+native[2][-1].to_bytes(5,'big')).hex():
        return None
    for i in (2,3,17,18):
        v = raw[i].split()
        hits, size = map(int,v[:2])
        if (not 0<size<=2*hits or hits>size or v[4:13]!=x[4:13] or v[17]!=result.hex()
                or (i>=17 and size!=(40>>(i-17)))):
            return None
    return result


def collect(old, out, build, verify):
    check((build/'pin').read_text()==pin(build,cw48.FILES) and
          digest(build/'main.cpp')=='d1d31a9c6292d2b0bd2d1be5cfade3fbd15a84f195139cf8d8d9fc7c56f9c01e',
          'build')
    seen, messages = set(), {}
    h, raw, logs = cw39.receipt(old/f'{SELECTED}-combined',pin(build,cw56.FILES),
                                SELECTED,'combined',seen,messages)
    check(h==WAVE,'selected audio')
    pair,gain,_ = cw46.score(SELECTED,'combined',h,raw,logs)
    check(pair=='WM' and not gain and corroborate(raw[1:],logs)==messages[SELECTED],
          'unsupported selected case')
    print('selected confirmed', flush=True)
    key = pin(build,FILES)
    if not verify:
        out.mkdir(mode=0o700, exist_ok=True)
    check({p.name for p in out.iterdir()} <= {f'{n}-{m}' for n in FRESH for m in cw46.MODES},'roster')
    matches = 0
    for n in FRESH:
        t, waves = Counter(), {}
        for m in cw46.MODES:
            folder = out/f'{n}-{m}'
            if not verify and not folder.exists():
                if m=='partial':
                    cw46.capture_partial(folder,build,key,n)
                else:
                    cw39.capture(folder,build,key,n,m)
            h, raw, logs = cw39.receipt(folder,key,n,m,seen,messages)
            print(n,m,flush=True)
            check(not any(s.startswith('observe ') for s in raw),'split activation')
            pair,gain,cost = cw46.score(n,m,h,raw,logs)
            check(not gain,'wrong length')
            result = corroborate(raw[1:],logs)
            if result is not None:
                check(pair=='WM' and m=='combined' and result==messages[n], 'false corroboration')
                matches += 1
                t['corroborated'] += 1
            if m in cw45.SIGNALS:
                t[pair] += 1
            samples = array('d',(folder/'wave').read_bytes())
            if m=='partial':
                check(samples==waves['combined'][:26752], 'stressed cut')
            elif m=='cut':
                check(samples==waves['clean'][:24192], 'cut')
            elif m!='other':
                waves[m] = samples
            t['rss'] = max(t['rss'],cost['rss'])
            for k in ('base_ns','scan_ns','extra_ns','records','prevented'):
                t[k] += cost[k]
        del waves['clean']
        cw45.verify_samples(waves)
        cw50.budget(t)
        check(t['records']==10,'coverage')
        print('draw',n,dict(t),flush=True)
    check(len(seen)==21,'identity')
    return matches>0


if __name__=='__main__':
    paths = [Path(v).resolve() for v in sys.argv[2:]]
    check(len(paths)==3 and all(not p.is_relative_to(ROOT) for p in paths)
          and sys.argv[1] in ('run','verify'),'usage')
    if not collect(*paths, sys.argv[1]=='verify'):
        sys.exit(3)
