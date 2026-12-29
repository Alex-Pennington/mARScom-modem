# SPDX-License-Identifier: GPL-3.0-or-later
"""Recount the original 603h x86 text output without rerunning the panel."""
from collections import Counter
from pathlib import Path
import re
import sys

from adjacent603h import ANCHORS, HELD


def tally(lines):
    records = {}
    for row in lines:
        if row.startswith('selected and fresh gains '):
            continue
        m = re.fullmatch(r"(\d+) (None|-1|0|1) \('([EMW])', (-?\d+), [0-9.]+, \d+\) "
                         r"\('([EMW])', (-?\d+), [0-9.]+, \d+\) same (True|False)",row)
        if not m:
            raise ValueError('unrecognized line')
        seed,arm,a,x,b,y,same = m.groups()
        key = int(seed), None if arm=='None' else int(arm)
        if key in records or any((s=='E') != (int(n)==0) or (s=='M' and int(n)!=-1)
                                 for s,n in [(a,x),(b,y)]):
            raise ValueError('duplicate or inconsistent result')
        records[key]=(a+b,same=='True')
    groups = {'selected':ANCHORS, 'signal':[t for t in HELD if t[1] is not None],
              'noise':[t for t in HELD if t[1] is None]}
    if set(records) != {(s,arm) for s,arm,_ in ANCHORS+HELD}:
        raise ValueError('wrong roster')
    for group,cases in groups.items():
        counts = Counter(records[s,arm] for s,arm,_ in cases)
        print(group,dict(counts))
        for i in range(2):
            print('E W M',*[sum(n for (pair,_),n in counts.items() if pair[i]==v) for v in 'EWM'])
    return records


if __name__ == '__main__':
    tally(Path(sys.argv[1]).read_text().splitlines())
