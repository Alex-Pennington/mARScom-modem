# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only validation of CW45. Never use these truth checks in a receiver."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

MARKER = bytes.fromhex('4b65a5b2')


def require(ok, name):
    if not ok:
        raise ValueError(name)


def state(row, truth, wid=0):
    if row[10] == '0':
        require(row[11] == '-1', 'end flag')
        return 'M'
    good = (row[2] == '1' and row[4:10] == ['1', str(wid), '1', '7', str(17+66*wid), '1']
            and row[10:12] == ['1', str(len(truth)*8)] and int(row[12]) > 0
            and bytes.fromhex(row[17]) == truth)
    return 'E' if good else 'W'


def check_words(stages, truth):
    # Four 40-bit words. Check every pass, including both pieces of a split marker.
    expect = (truth+MARKER).ljust(20, b'\0')
    require(len(truth) in (14, 15) and len(stages) == 4, 'extent')
    for j, word in enumerate(stages):
        value = int.from_bytes(expect[5*j:5*j+5], 'big')
        require(word == (value, value, value), f'local disagreement at word {j+1}')


def inspect_combined(lines, records, truth):
    x = lines[1].split()
    require(lines[3] == 'prefix 1' and x[4:13] == '1 0 1 7 17 1 0 -1 2'.split()
            and bytes.fromhex(x[17]) == truth[:10], 'carried prefix')
    words = {0: [], 1: [], 2: []}
    for line in lines[8:]:
        arm, quality, alt, weak, first, second, last = line.split()
        words[int(arm)].append(tuple(map(int, (first, second, last))))
    require(len(words[0]) == 3 and lines[10].split()[3] == '1'
            and words[0][2][0] != words[0][2][1], 'weak word')
    for i in range(2):
        value = int.from_bytes(truth[5*i:5*i+5], 'big')
        require(words[0][i] == (value,)*3, 'unstable native prefix')
    for i, count in enumerate((40, 20)):
        v = lines[4+i].split()
        require(v[:3] == [str(count), str(count), '0'] and v[4:9] == '1 0 1 7 17'.split()
                and v[9:13] == ['1', '1', str(len(truth)*8), '4']
                and bytes.fromhex(v[17]) == truth, 'local end')
        check_words(words[1+i], truth)
    counts = []
    for width in ('256', '512'):
        hits = [int(s.split()[-1]) for s in records[:-2] if s.split()[0] == width]
        require(2*sum(hits) >= len(hits) > 0, 'activity')
        counts.extend([sum(hits), len(hits)])
    require(counts == list(map(int, records[-2].split()[2:])), 'activity receipt')
    return counts


def audit(out):
    totals = Counter()
    seen = set()
    modes = ('dual', 'third', 'dip', 'combined', 'clean', 'other', 'cut', 'null', 'nullcw')
    expected = {f'{n+i}-{m}' for n in (26138204, 26138304) for i in range(2) for m in modes}
    require({p.name for p in out.iterdir()} == expected, 'roster')
    messages = {}
    for folder in sorted(out.iterdir()):
        _, n, m, h, lines, records = json.loads((folder/'row.json').read_text())
        require(folder.name == f'{n}-{m}' and h not in seen
                and h == sha256((folder/'wave').read_bytes()).hexdigest(), 'waveform')
        seen.add(h)
        msg, cpu, extra, rss, peak, used, mask = lines[0].split()
        truth = bytes.fromhex(msg)
        require(len(truth) == 15-n%2 and messages.setdefault(n, truth) == truth, 'truth')
        totals['native_ns'] += int(cpu)
        totals['extra_ns'] += int(extra)+int(records[-1].split()[1])
        totals['peak_KiB'] = max(totals['peak_KiB'], int(peak))
        x, y = (s.split() for s in lines[1:3])
        pair = state(x, truth, int(m == 'other')) + state(y, truth, int(m == 'other'))
        if m == 'combined':
            require(pair == ('MM' if n % 2 else 'ME'), 'combined')
            print(n, pair, len(truth)-10, inspect_combined(lines, records, truth))
        elif m in ('null', 'nullcw', 'cut'):
            require(x == y and pair == 'MM' and (m == 'cut' or x[4] == x[9] == '0'), 'negative')
        else:
            require(x == y and pair == 'EE', 'positive')
        totals[pair] += 1
    for n in (26138204, 26138304):
        require(messages[n][:-1] == messages[n+1], 'paired payload')
    print(dict(totals), 'overhead percent', 100*totals['extra_ns']/totals['native_ns'])


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
