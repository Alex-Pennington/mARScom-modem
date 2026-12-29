# SPDX-License-Identifier: GPL-3.0-or-later
"""Guard crossover on one failure and a separate same-direction challenge."""
import json
import math
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from neighbor603n import (build, choose, parse, image, MANIFEST, score, run,
                          DISCOVERY, CONTROLS, EDGE, reduced)


PRIOR = DISCOVERY + CONTROLS + EDGE
CHALLENGE = (4803131,4809371,4803006,4905711,4907176,4904076)


def select(files):
    for order,arch in enumerate(('arm64','x86_64'),1):
        ranked = []
        for i in range(648):
            for row in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                seed = row[0][0]
                if seed==4901529:
                    assert order==2
                    yield order,row
                if seed in PRIOR or (order==2 and seed<4900016):
                    continue
                if score(row)=='WEE' and row[2][1][6:8]==[1,1]:
                    stock = row[2][0]
                    errors = (int(stock[-1],16)^int(row[1],16)).bit_count()
                    ranked.append((errors,stock[3],seed,row))
        for _,_,_,row in sorted(ranked)[:3]:
            yield order,row


def cross(log,margins):
    values = {}
    for line in log:
        if line.startswith('Cross603 '):
            _,g,l,v = line.split()
            key = int(g),int(l)
            assert key not in values
            values[key] = float.fromhex(v)
    assert len(values)==18 and all(map(math.isfinite,values.values()))
    for g in (11,16,27):
        for l in (-27,-16,-11,11,16,27):
            v = values[g,l]
            if abs(l)==g:
                assert v==margins[l]
            print('guard',g,'lag',l,'margin',v)


def test(root,d):
    rows = list(select(image(root,MANIFEST)))
    assert tuple(r[0][0] for _,r in rows if r[0][0]!=4901529)==CHALLENGE
    assert len(rows)==7
    build(d,True)
    retained = 0
    for order,row in rows:
        seed = row[0][0]
        with TemporaryDirectory() as tmp:
            _,pair,log = run(row[0],order,Path(tmp)/'wave',exe=d/'probe')
        assert pair==reduced(row)
        (d/str(seed)).write_text('\n'.join(l for l in log if l.startswith(('Fit603 ','Test603 '))))
        fits,tests = parse(seed,d)
        (p,(native,cv,vals)), = tests.items()
        if seed==4901529:
            cross(log,vals)
        near,lag = choose(fits,p,native)
        print(seed,p,native,cv,near,lag,vals.get(lag),flush=True)
        if seed!=4901529 and lag is not None and vals[lag]<=0:
            retained += 1
    print('retained',retained,'of',len(CHALLENGE))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    test(*map(Path,sys.argv[1:]))
