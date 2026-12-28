"""Regression assertions for the observed 647 defects, never an acceptance test."""
import json
from pathlib import Path
import sys

from period647 import analyze
from persist647 import SEEDS, NAMES, require


def check(out, path):
    rows = [json.loads(l) for l in path.read_text().splitlines()]
    cases = {(r['seed'], r['name']):r for r in rows}
    require(len(rows)==len(cases)==24, 'inventory')
    for key, expected in (("selected", (2,2)), ("alternate", (1,2))):
        changes = tuple(sum(r[key][i] for r in rows if not r["fallback"]) for i in (3,4))
        require(changes==expected, "weight sensitivity")
    for s in SEEDS:
        for name in NAMES:
            r = cases[s,name]
            fallback = s==6470102 and name in ('noise','earlyNoise')
            require(r['fallback']==fallback, 'fallback status')
            if fallback:
                require(r['flag'] is None and r['ok'] and r['exact'] and r['seq'], 'fallback only')
                continue
            bad = name in ('early','return151','return273')
            rejected = name in ('return33','late33','earlyNoise')
            incomplete = name in ('legacy','cut')
            require(bool(r['ok'])== (not rejected), 'acceptance '+name)
            require(r['flag']==(bad or name in ('return33','earlyNoise')), 'votes '+name)
            require(not any(r['pre_extra']), 'early extension')
            if bad:
                require(r['errors']>=1598 and r['length']==270 and not r['seq'], 'inversion')
                require(r['pre_errors'][0]>=718 and r['pre_errors'][1]==720, 'early corruption')
                require(r['lead']>0 and r['alternate'][0]==0, 'earlier alternate')
            elif incomplete:
                require(r['length']==180 and not r['errors'] and not r['seq'], 'marker-free')
                require(r['padded']==(name=='legacy'), 'padding')
            elif name not in ('return33','earlyNoise'):
                require(r['exact'] and r['seq'], 'exact including rejected control')
            if not bad:
                require(not any(r['pre_errors']), 'other passing corruption')
        for name in ('normal','early'):
            for start, votes, a, b, sparse, count in analyze(out,out/str(s)/name):
                inverted = name=='early'
                require((count>140)==inverted, 'all usable frame majority')
                require(sparse==(inverted != (start==64)), 'sparse counterexample')
                require((b==0 and a>=684) if inverted else (a==0 and b>=684), 'prefix')
    print('647 waveform and codec diagnostics reproduced')


if __name__=='__main__':
    check(*(Path(x).resolve() for x in sys.argv[1:]))
