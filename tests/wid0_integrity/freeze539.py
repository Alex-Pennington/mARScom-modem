# SPDX-License-Identifier: GPL-3.0-or-later
"""Freeze the two historical projected replacements before any label audit.
Retain the actual union for scoring. Keep all arrays in private scratch.
"""
from pathlib import Path
from hashlib import sha256
from unittest.mock import patch
import numpy as np
import json
import pair535
from transfer536 import ROOT, grid, passes, read, estimate, BANDS, shape, project

OUT = Path('freeze539')
TARGET = 5350501
CASES = [(TARGET,(4,5)),(5351501,(7,8)),(5370503,(4,))]


def freeze():
    OUT.mkdir(exist_ok=True,mode=0o700)
    p = ROOT/str(TARGET)
    digest = sha256((p/'audio').read_bytes()).hexdigest()
    assert digest==(p/'ready').read_text()
    path = OUT/'choices.npz'
    if not path.exists():
        record = dict(digest=digest)
        original = pair535.score
        def store(model,words):
            i = 4 if 'words4' not in record else 5
            values = original(model,words)
            record[f'words{i}'] = words
            record[f'values{i}'] = values
            return values
        with patch.object(pair535,'score',store),patch.object(pair535,'replay',lambda s,a,e:e):
            selected,indices = pair535.decide(TARGET,json.loads((p/'receiver').read_text())[4][0])
        assert indices==[4,5]
        for i in indices:
            record[f'choice{i}'] = selected[i]
        temp = path.with_suffix('.tmp.npz')
        np.savez(temp,**record)
        temp.replace(path)
    with np.load(path) as saved:
        assert str(saved['digest'])==digest
        chosen = {}
        for i,n in [(4,8069),(5,3256)]:
            words = saved[f'words{i}']
            pick,gap,ok = pair535.lead(words,pair535.combine(saved[f'values{i}']))
            assert len(words)==n and ok and pick==saved[f'choice{i}']
            chosen[i] = pick
        return chosen


if __name__=='__main__':
    choices = freeze()
    r = read(TARGET)
    band = BANDS[estimate(r)[-1][0]]
    for i,w in choices.items():
        z = grid(TARGET,i,ROOT,'stock')
        for name,m in [('native pulse',z),('matched pulse',shape(z,band,r.frequency,z.lag))]:
            lists = [project(m,j) for j in range(3)]
            print(i,name,'present / additive winner / fixed winner',
                  [(int(w in ws),int(w==b),int(w==c)) for ws,b,c in lists],flush=True)
