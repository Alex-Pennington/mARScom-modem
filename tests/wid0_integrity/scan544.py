# SPDX-License-Identifier: GPL-3.0-or-later
"""Receiver-only gate inventory on a closed set of private SHORT captures.
Call the smooth proposal only after a guarded abstention on one interior
dispute. Preserve every decision already made by the guarded rule.
"""
from collections import Counter
from unittest.mock import patch
from time import process_time
from paired543 import proposals, screen, copy, np
from freeze543 import receiver, choose, shifted, times, root, sha256, json
from guarded541 import stock, propose

ARCHIVE = [4806902, 5300401, 5302203, 5310204, 5320602, 5350501, 5350502,
           5350503, 5351501, *range(5360501,5360507), *range(5370501,5370509),
           *range(5390501,5390509), *range(5410501,5410509),
           *range(5411501,5411507), *range(5420501,5420509)]


def eligibility(s, original):
    if not all(original[:3]) or original[3] != 4*len(original[-1]):
        return 'incomplete', None
    rows = [stock.block(s,j) for j in range(original[4])]
    disputes = [j for j,(_,passes) in enumerate(rows) if len(set(passes))>1]
    if not disputes:
        return 'agreed', None
    if len(disputes)>1:
        return ('adjacent' if len(disputes)==2 and disputes[1]==disputes[0]+1
                else 'separated'), None
    i = disputes[0]
    if i<1 or (i+2)*40>original[3]:
        return 'boundary', None
    if not rows[i][0][1]:
        return 'zero lag', None
    assert all(len(set(rows[j][1]))==1 for j in (i-1,i+1))
    return 'eligible', i


def fallback(s,i,z,base,band,d,f):
    hz = choose(s,i,band,d,f)
    if hz is None:
        return None,'frequency',None
    rot = np.exp(-2j*np.pi*hz*times(z)*1280/4800)
    models = [shifted(z,band,f,d,j-1) for j in range(3)]
    pools = proposals(z,models,rot,z.y,True)
    words = np.unique(np.concatenate(pools+[np.array(base)]))
    m = copy(models[1])
    m.y = z.y*rot
    pick,stage = screen(m,pools,words)
    if pick is None:
        return None,stage,None
    if pick==base[-1]:
        return pick,'confirm',None
    def quality(w):
        return stock.fit(z,stock.matrix(z,w)).max()
    lead = quality(pick)-max(quality(w) for w in base if w!=pick)
    if lead<=1e-10:
        return None,'native veto',1000*lead
    return pick,'change',1000*lead


def evaluate(s):
    p = root/str(s)
    spec,_,_,digest,[original] = json.loads((p/'receiver').read_text())
    assert sha256((p/'audio').read_bytes()).hexdigest()==digest==(p/'ready').read_text()
    gate,i = eligibility(s,original)
    if i is None:
        return gate,None,None
    z,base,band,d,f = receiver(s,i)
    assert z.lag and list(base)==list(stock.block(s,i)[1])
    guarded,why = propose(z,base,lambda:(band,d,f))
    if guarded is not None:
        return gate,why,None
    pick,stage,lead = fallback(s,i,z,base,band,d,f)
    print(s,i,why,stage,lead,flush=True)
    if stage=='change':
        with patch.object(stock,'propose',lambda a,b:(pick,stage)):
            result,reason = stock.decide(s,original)
        assert reason=='edited '+str([i]) and original[:-1]==result[:-1]
        ref = (p/'reference').read_text()
        print('stock=guarded vs fallback', [stock.outcome(r,ref,spec[8]) for r in (original,result)])
    return gate,why,stage


if __name__=='__main__':
    start = process_time()
    assert len(set(ARCHIVE))==len(ARCHIVE)==53
    counts = Counter()
    for seed in ARCHIVE:
        row = evaluate(seed)
        if row[1]:
            print(seed,row,flush=True)
        counts[row] += 1
    print(counts,process_time()-start)
