# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline paired stationary interference pilot and independent transfer check."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

from final605 import build as compile_pair, checked, collect, label, trial
from order523 import change
import pulse610


def cases(base=26124100):
    checked(base in (26124100, 26124200), 'unknown panel')
    for i in range(14):
        modes = ('cw', 'dual', 'sweep') if i < 8 else (('clean', 'null', 'nullcw')[(i-8)//2],)
        for j, mode in enumerate(modes):
            yield [base+i, mode, '01' if (i+j)%2 == 0 else '10']


def fixture(src):
    s = pulse610.fixture(src)
    s = change(s, ' inline bool pulse610;', '')
    s = change(s, '    pulse610=mode=="pulse";', '')
    s = change(s, pulse610.BLANK, Path(__file__).with_suffix('.h').read_text())
    s = change(s, 'if(mode=="null")', 'if(mode=="null" || mode=="nullcw")')
    s = change(s, '    bool replay=', '''
    if(mode=="cw" || mode=="sweep" || mode=="nullcw"){
        int i=seed%100, j=i%8;
        const double amp=std::sqrt(2*stats.span.power);
        const double hz=501.37+283.71*j;
        const double span=mode=="sweep" ? (i%2 ? -160. : 160.) : 0.;
        for(size_t t=0;t<audio.size();++t){
            double f=hz+span*0.5*t/(audio.size()-1);
            audio[t]+=amp*std::cos(0.73*i+cw01::tau*f*t/kSampleRate);
        }
    }
    bool replay=''')
    return change(s, 'blank610(original,input)', 'cw01::subtract(original,input)')


def build(src, out):
    compile_pair(src, out, (fixture, lambda s: s, lambda s: s))


def evaluate(row):
    (seed, mode, _), _, truth, (a, b) = row
    x, old, flags = a
    y, new, (mhz,) = b
    checked(len(x) == len(y) == 13 and flags == [0] and min(x[8], y[8]) > 0, 'fields')
    checked(mhz == 0 or 300000 <= mhz <= 2700000, 'frequency')
    checked(len(bytes.fromhex(truth)) == 15-seed%2, 'length')
    checked(mhz or (x[:8] == y[:8] and old == new), 'unexplained change')
    kind = 'null' if mode.startswith('null') else mode
    pair = label(kind, truth, a) + label(kind, truth, b)
    return pair, Counter(
        activated=int(mhz > 0), stock_acq=x[0], trial_acq=y[0],
        stock_id=x[1], trial_id=y[1], stock_eom=x[2], trial_eom=y[2],
        lost_acq=int(kind != 'null' and x[0] and not y[0]),
        marker=int(x[2] and x[2:4] != y[2:4]),
        fragment=int(pair == 'MM' and old != new),
        wrong_change=int(pair == 'WW' and old != new),
        stock_ns=x[8], trial_ns=y[8])


def decision(p, c):
    for mode, n in Counter(m for _, m, _ in cases()).items():
        checked(sum(p[mode].values()) == n, 'coverage')
    if any(c[k]['activated'] for k in ('clean', 'dual', 'sweep', 'null')):
        return 'reject control activation'
    if p['clean']['EE'] != 2 or any(p[k]['MM'] != 2 for k in ('null', 'nullcw')):
        return 'reject clean or noise'
    if any(c['all'][k] for k in ('lost_acq', 'marker', 'fragment', 'wrong_change')):
        return 'reject changed release or acquisition'
    if any(p['all'][k] for k in ('EW', 'EM', 'MW')):
        return 'reject integrity failure'
    if not c['cw']['matched_repair']:
        return 'stop no matched wrong repair'
    return 'matched repair'


def report(dest, base=26124100):
    p, c = defaultdict(Counter), defaultdict(Counter)
    hashes, messages, pairs = set(), {}, {}
    rss = 0
    for i, case in enumerate(cases(base)):
        row = json.loads((dest/f'{i:02d}.json').read_text())
        args, digest, truth, arms = row
        seed, mode, _ = case
        digest = bytes.fromhex(digest)
        checked(args == case and len(digest) == 32 and digest not in hashes, 'case or waveform')
        checked(messages.setdefault(seed, truth) == truth, 'unpaired payload')
        hashes.add(digest)
        pair, cost = evaluate(row)
        pairs[seed, mode] = pair
        rss = max(rss, *(a[0][12] for a in arms))
        if mode == 'cw' or pair not in ('EE', 'MM'):
            print('event', seed, mode, pair, arms[1][2], [a[0][:5] for a in arms])
        for k in (mode, 'all', 'noise' if mode.startswith('null') else 'signal'):
            p[k][pair] += 1
            c[k].update(cost)
    checked(len(hashes) == 30 and len(messages) == 14, 'coverage')
    for s in range(base, base+8):
        if pairs[s, 'dual'] == 'EE':
            c['cw']['matched_repair'] += int(pairs[s, 'cw'] == 'WE')
            c['cw']['matched_miss_gain'] += int(pairs[s, 'cw'] == 'ME')
    for k in p:
        print(k, dict(p[k]), dict(+c[k]))
    print('process high water KiB', rss)
    print(decision(p, c))
    return p, c


def run(out, base):
    dest = out/str(base)
    trial(out/'probe', dest, lambda: cases(base), collect)
    return report(dest, base)


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'transfer':
        run(Path(sys.argv[2]), 26124200)
    elif len(sys.argv) == 3:
        src, dest = map(Path, sys.argv[1:])
        build(src, dest)
        run(dest, 26124100)
    else:
        raise SystemExit('cw01.py order523 new-private-output | cw01.py transfer output')
