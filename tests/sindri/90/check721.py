"""Classify complete paired receiver events from 721."""
from pathlib import Path
from collections import Counter
import json
import sys
from receiver721 import SENTINELS, FRESH, LABELS


def check(path):
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    keys = list(SENTINELS.items())+[(s,l) for s in FRESH for l in LABELS]
    assert len(rows) == len({r['pcm'] for r in rows})
    totals = {}
    for r, (seed, label) in zip(rows, keys, strict=True):
        assert (r['seed'], r['label']) == (seed, label)
        group = 'prior' if seed in SENTINELS else ('stress' if label == '00' else 'fresh')
        total = totals.setdefault(group, Counter())
        a, b = r['stock'], r['trial']
        size = 120 if label=='short' else 240
        for e in (a,b):
            assert e['ok'] and e['eom'] and e['clean'] and e['end']=='eom'
            assert e['detected']=='12800US' and e['bits']==8*size and e['n']==size
            assert (not e['bad']) == e['exact'] == (r['truth']==e['digest'])
            assert e['bad'] == sorted(set(e['bad'])) and all(0<=j<8*size for j in e['bad'])
        transition = ('E' if a['exact'] else 'W')+('E' if b['exact'] else 'W')
        total[transition] += 1
        new = set(b['bad'])-set(a['bad'])
        total.update(stock=len(a['bad']), trial=len(b['bad']), introduced=len(new))
        print(seed,label,transition,len(a['bad']),len(b['bad']),len(new))
        if seed==7210104:
            assert 113 in b["bad"] and (label=="00" or b["bad"]==[113])
    for name, c in totals.items():
        print(name,dict(c))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    check(Path(sys.argv[1]))
