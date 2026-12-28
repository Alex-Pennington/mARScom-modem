"""Exploratory post-selection check. Summarize 646 and 647 independently."""
import json
from pathlib import Path
import sys
from collections import defaultdict


def summarize(path):
    counts = defaultdict(list)
    for line in path.read_text().splitlines():
        row = json.loads(line)
        if row['fallback']:
            counts['fallback'].append(None)
            continue
        r = row.get('stream',row)
        opposed = sum(max(0,min(285,b)-max(5,a)+1) for a,b in r['opposed'])
        category = ('rejected' if not r['ok'] else 'wrong' if r['errors']
                    else 'exact' if r['exact'] else 'other')
        counts[category].append(opposed)
    for k,v in sorted(counts.items()):
        bounds = () if k=="fallback" else (min(v),max(v))
        print(path.name,k,len(v),*bounds)


if __name__=='__main__':
    for arg in sys.argv[1:]:
        summarize(Path(arg))
