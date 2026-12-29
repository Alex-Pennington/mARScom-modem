# SPDX-License-Identifier: GPL-3.0-or-later
"""Disjoint post-decode check on export-matched zero-call traces."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from common604 import DEST, bits, reduced, run, score, select
from flat_receipts import MANIFEST, image
from marker604d import MARK, shadow
from support604 import extract

ROSTER = [4809452,4809321,4802369,4803458,4803495,4805581,
          4908170,4908365,4901397,4903992,4909490,4908819]


def cases(files, start=0, exact=3, wrong=3):
    old = {r[0][0] for _,r in select(files)}
    for order,arch in enumerate(('arm64','x86_64'),1):
        pool = [r for i in range(1,648)
                for r in json.loads(files[f'39-{arch}/results/batch-{i:04d}.json'])[2]
                if r[0][0] not in old and r[0][1]==-3 and r[0][8]=='dual'
                and r[2][0][5]==0 and r[2][0][2] and r[2][0][3]==4*len(r[1])]
        pool.sort(key=lambda r:sha256(f'604e/{r[0][0]}'.encode()).digest())
        for label,count in zip("EW",(exact,wrong)):
            for row in [r for r in pool if score(r)[0]==label][start:start+count]:
                yield order,row


def capture(order,row):
    t,truth,(base,_) = reduced(row)
    with TemporaryDirectory() as tmp:
        _,replica,log = run(t,order,Path(tmp)/'wave',exe=DEST/'probe')
    assert replica==reduced(row)
    words = []
    for line in log:
        if line.startswith('W604 '):
            _,weak,q,alt,a,b = line.split()
            assert (float(q)<.25)==bool(int(weak))
            words.append([a[-6:]+a[:-6],b[-6:]+b[:-6],[],float(q),int(alt)])
        if line.startswith('S604 '):
            words[-1][2].append(line.split()[1:])
    assert len(words)==base[4] and all(len(c)==40*(a!=b) for a,b,c,_,_ in words)
    return words


def trace(order,row):
    t,truth,(base,_) = reduced(row)
    words = capture(order,row)
    stock,trial,end = shadow(words)
    assert stock[:end]==bits(base[-1]) and trial.find(MARK)==end==base[3]
    disputes = []
    for i,(_,_,samples,q,_) in enumerate(words):
        if samples and q>=.25 and (i+1)*40<=end:
            same,m,x,y = extract(samples)
            votes = (m*(abs(x)**2-abs(y)**2)).sum(axis=1)
            disputes.append((i,int(sum(votes>0)),int(sum(~same))))
    errors = [sum(u!=v for u,v in zip(bits(truth),s[:end],strict=True)) for s in (stock,trial)]
    print(t[0],errors,disputes,flush=True)
    if stock!=trial and errors[1]:
        raise ValueError('STOP changed wrong or exact loss')
    return stock!=trial


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    study = list(cases(image(Path(sys.argv[1]),MANIFEST)))
    assert [r[0][0] for _,r in study]==ROSTER
    print('repairs',sum(trace(o,r) for o,r in study))
