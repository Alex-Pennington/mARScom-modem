# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit native candidates against independent Python scores, then replay edits.
Private scratch. Run check before fresh. Keep per-case files outside Git."""
from hashlib import sha256
import os, subprocess, json, sys
from gate530 import (np, root, read, grid, choose, changed, candidates, support,
                     replay, outcome, capture, archive, unpack, word, decode)
from neighbor530 import folds
from verify529 import metrics
from native531 import dest


def native(seed,size):
    p = root/str(seed)
    t,order,noise,sha,[stock] = json.loads((p/'receiver').read_text())
    assert (p/'ready').read_text()==sha==sha256((p/'audio').read_bytes()).hexdigest()
    args = [dest/'probe',t[0],'short',*t[1:],order,'read',p/'audio']
    env = dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',SIZE531=str(size))
    proc = subprocess.run(list(map(str,args)),env=env,text=True,capture_output=True,check=True,timeout=180)
    assert not proc.stderr
    _,result,cost,*lines = proc.stdout.splitlines()
    _,*data,payload = result.split(' ')
    assert [*map(int,data[:8]),payload]==stock
    times = [int(data[8])/1e6,int(data[9])/1e6,int(data[10])/1e6]
    times.extend(int(x)/1e6 for x in cost.split()[1:5])
    peak = int(cost.split()[5])
    assert peak>0
    guards,proposals,scores = [],{},{}
    for line in lines:
        kind,*args = line.split()
        if kind=='guard':
            guards.append(list(map(float,args)))
        elif kind=='proposal':
            i,*words = map(int,args)
            assert i not in proposals
            proposals[i] = words
        else:
            assert kind=='scores'
            i,w = map(int,args[:2])
            scores[i,w] = np.array(args[2:],float)
    return np.array(guards),proposals,scores,times+[peak]


def evaluate(seed,bench):
    path = root/str(seed)
    sha,[stock],trace = read(seed)
    blocks = changed(seed,stock,trace)
    guard = [False,False]
    evidence = {'seed':seed,'blocks':blocks,'id':stock[:2],'cost':{},'guard':guard,
                'div':[],'err':0.,'preerr':0.,'votes':[]}
    if blocks:
        gains = np.array([support(seed)[1],folds(seed)])
        guard[:] = (gains.min(1)>0).tolist()
    edits = {}
    sizes = [0,3,4] if bench else [3,4]
    j = seed%len(sizes)
    for size in sizes[j:]+sizes[:j]:
        g,proposals,scores,cost = native(seed,size)
        evidence['cost'][str(size)] = cost
        if not size:
            assert not proposals
            continue
        if blocks:
            evidence['preerr'] = max(evidence['preerr'],float(abs(g-gains).max()))
            np.testing.assert_allclose(g,gains,atol=1e-10,rtol=0)
        assert sorted(i for i in proposals if all(stock[:3]) and (i+1)*40<=stock[3])==blocks
        for i in blocks:
            old,refined,wide,parents = candidates(seed,i,trace)
            parent = int(parents[0])
            last = wide if size==4 else parent
            z = grid(seed,'stock',i)
            pick = choose(z,old,refined,last,[parent])
            assert proposals[i]==[old,refined,parent,last,pick]
            pool = {old,refined,parent,last}
            assert pool=={w for k,w in scores if k==i}
            for w in pool:
                expected = 1+metrics(z,w)[3:]
                evidence['err'] = max(evidence['err'],float(abs(scores[i,w]-expected).max()))
                np.testing.assert_allclose(scores[i,w],expected,atol=1e-10,rtol=0)
            full = choose(z,old,refined,wide,parents)
            if pick!=full:
                evidence['div'].append([i,size])
            evidence['votes'].append([i,size,len(pool),pick!=old])
            for k in range(2):
                if guard[k] and old!=pick:
                    edits.setdefault((size,k),{})[i] = (old,pick)
    outputs = {'stock':stock}
    checked = {():stock}
    for size in (3,4):
        for k in range(2):
            plan = edits.get((size,k),{})
            signature = tuple(sorted(plan.items()))
            if signature not in checked:
                final = replay(seed,stock,plan)
                expected = unpack(stock[-1])
                for i,(old,pick) in plan.items():
                    assert (i+1)*40<=stock[3] and word(expected[i*40:i*40+40])==old
                    expected[i*40:i*40+40] = decode(pick)
                assert final[:5]==stock[:5] and final[-1]==np.packbits(expected).tobytes().hex()
                checked[signature] = final
            outputs[str(size)+str(k)] = checked[signature]
    # No labels used by the decision or endpoint checks.
    mode = json.loads((path/'receiver').read_text())[0][8]
    ref = (path/'reference').read_text()
    evidence['mode'] = mode
    evidence['results'] = {k:outcome(v,ref,mode) for k,v in outputs.items()}
    return evidence


def execute(group):
    log = dest/group
    log.mkdir(exist_ok=True)
    if group=='check':
        seeds = sorted([x[2] for x in archive()]+[5301202,5301204])
    else:
        from screen531 import cases
        specs = list(cases())
        seeds = [x[2] for x in specs]
    for j,seed in enumerate(seeds):
        target = log/str(seed)
        if target.exists():
            continue
        if group!='check':
            capture(*specs[j])
        else:
            _,[stock],traces = read(seed)
            if not changed(seed,stock,traces):
                continue
        row = evaluate(seed,group=='check')
        tmp = target.with_suffix('.tmp')
        tmp.write_text(json.dumps(row))
        tmp.rename(target)
        print(seed,row['blocks'],row['guard'],row['err'],row['preerr'],
              [x[0] for x in row['results'].values()],flush=True)


if __name__=='__main__':
    assert sys.argv[1:] in [['check'],['fresh']]
    execute(sys.argv[1])
