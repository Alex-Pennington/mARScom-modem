# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress a one-sample local delay fit on partial damage and partial repair."""
from pathlib import Path
import json
import sys

from neighbor603n import LAGS, check, image, MANIFEST, choose, parse, score
from direction603o import PRIOR, CHALLENGE
from payload_audit import block_errors, fixture


def local(fits,p,native):
    near,_ = choose(fits,p)
    if len(near)<2:
        return None
    sums = {k: sum(fits[i][k] for i in near) for k in LAGS if abs(k-native)<=1}
    winners = [k for k,v in sums.items() if v==max(sums.values())]
    return winners[0] if len(winners)==1 else None


def select(root):
    data = image(root,MANIFEST)
    selected = {}
    for arch in ('arm64','x86_64'):
        rows = []
        changes = {}
        for i in range(648):
            for r in json.loads(data[f'39-{arch}/results/batch-{i:04d}.json'])[2]:
                seed = r[0][0]
                if seed in PRIOR+CHALLENGE or (arch=='x86_64' and seed<4900016):
                    continue
                a,b = r[2]
                if score(r)!='WWW' or b[6:8]!=[1,1] or a[3]!=b[3] or a[3]!=len(r[1])*4 or a[-1]==b[-1]:
                    continue
                da,db = [(int(z[-1],16)^int(r[1],16)).bit_count() for z in (a,b)]
                assert r[1]==fixture(seed)
                changes[seed]=[(i,e) for i,e in enumerate(block_errors(r[1],a[-1],b[-1])) if any(e[2:])]
                rows.append((db-da,seed))
        assert len(rows)==130
        ranked = sorted(rows)
        for delta,seed in ranked[:2]+ranked[-2:]:
            (block,(old,new,fixed,added)), = changes[seed]
            assert new-old==added-fixed==delta
            print('block',seed,block,old,new,fixed,added)
            selected[seed] = delta
    assert len(selected)==8
    return selected


def summary(d,targets):
    for seed,delta in targets.items():
        fits,tests = parse(seed,d)
        for p,(native,cv,vals) in tests.items():
            lag = local(fits,p,native)
            print(seed,p,delta,native,lag,vals.get(lag),
                  'local/all positive',sum(v>0 and abs(k-native)<=1 for k,v in vals.items()),
                  sum(v>0 for v in vals.values()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    root,prior,challenge,d = map(Path,sys.argv[1:])
    summary(prior,dict.fromkeys(PRIOR))
    summary(challenge,dict.fromkeys(CHALLENGE))
    selected = select(root)
    if d.exists():
        raise FileExistsError(d)
    check(root,d,tuple(selected))
    summary(d,selected)
