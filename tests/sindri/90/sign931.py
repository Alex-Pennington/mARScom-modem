"""Classify the 930 interventions by which decoded path the value supports."""
from collections import Counter
from pathlib import Path
import sys

from agree922 import load
from metric916 import encode
from support929 import observe

# Compressed fixed 930 table. Neither payload nor recording is included.
TABLE = {
    'fresh': {'exact':[33], 'added':[31,36,45], 'same':[30,46,47,48,50,51]},
    'short': {'exact':[58,72], 'partial':[70], 'added':[61], 'same':[59,64,66,67,69,71,74,75]},
}


def run(fresh,short):
    totals = Counter()
    for label,path in [('fresh',fresh/'9240101-noise'),('short',short/'noise')]:
        _,v = load(path)
        emitted,terminal,mask = observe(v,1920)
        left,right = list(encode(emitted)),list(encode(terminal))
        diffs = {i-1260:2*v[i]*(right[i]-left[i]) for i in mask}
        results = {j:k for k,sites in TABLE[label].items() for j in sites}
        assert results.keys()==diffs.keys() and len(results)==sum(map(len,TABLE[label].values()))
        counts = Counter()
        for j,d in diffs.items():
            support = 'terminal' if d<0 else 'emitted' if d>0 else 'neutral'
            counts[support,results[j]] += 1
        print(label, sorted(diffs.items()),sum(diffs.values()),sorted(counts.items()))
        totals.update(counts)
    assert totals.total()==22
    print(sorted(totals.items()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*map(Path,sys.argv[1:]))
