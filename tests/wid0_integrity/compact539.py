# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline delivered-word proposal. Two closed survivors per initial state.
Use receiver observations and native templates only. No truth during decisions.
"""
from time import process_time
from unittest.mock import patch
from freeze539 import ROOT, np, json, grid, passes
import project532
from list514 import paths
from refit536 import held, fixed, refits
from audit525 import matrix, fit
from adjacent535 import replay, outcome, block
from trace529 import marker, unpack


def propose(z,base,width=2):
    # Keep each timing's fixed-fit leader. Include the three inexpensive
    # additive leaders, every native pass, and all central survivors.
    with patch.object(project532,'paths',lambda q,n:paths(q,width)):
        results = [project532.project(z,j) for j in range(3)]
    fixed_leaders = {r[2] for r in results}
    if len(fixed_leaders)!=1:
        return None,'timing'
    pick = fixed_leaders.pop()
    if pick==base[-1]:
        return pick,'preserved'
    rivals = list(base)+[r[1] for r in results]
    words = np.unique(np.r_[results[1][0],rivals,pick])
    # Also require the stock waveform metric to prefer the replacement
    # to all native passes. Independent fits for each 20 ms segment.
    quality = {w:fit(z,matrix(z,w)).max() for w in set(base)|{pick}}
    if any(quality[pick]<=quality[w]+1e-10 for w in base if w!=pick):
        return None,'native'
    shared = fixed(z,words,held(z,4))[:,1]
    guarded = refits(z,words,4)[:,1]
    for name,v in [('shared',shared),('guarded',guarded)]:
        if v[words==pick].item()<=max(0.,v[words!=pick].max())+1e-10:
            return None,name
    return pick,'replace'


def decide(s,stock):
    if not all(stock[:3]) or stock[3]!=4*len(stock[-1]):
        return stock,'no complete delivery'
    n = stock[3]//40
    rows = [block(s,j) for j in range(stock[4])]
    disputed = [i for i,(_,words) in enumerate(rows) if len(set(words))>1]
    if not disputed:
        return stock,'agreed'
    if len(disputed)>2 or disputed[-1]-disputed[0]>1:
        return stock,'separated'
    if min(disputed)<1 or max(disputed)+1>=n:
        return stock,'boundary'
    edits = {}
    for i in disputed:
        meta,base = rows[i]
        if not meta[1]:
            return stock,'no lag'
        z = grid(s,i,ROOT,'stock')
        proposal,why = propose(z,base)
        if proposal is None:
            return stock,why
        if proposal!=base[-1]:
            edits[i] = proposal
    if not edits:
        return stock,'confirmed'
    # Original parser must keep all other bits and counters. An assertion
    # failure invalidates the study rather than allowing a partial edit.
    result = replay(s,stock,edits)
    assert result[:-1]==stock[:-1]
    from mix535 import decode
    all_bits = np.concatenate([decode(edits.get(i,base[2])) for i,(_,base) in enumerate(rows)])
    np.testing.assert_array_equal(all_bits[:stock[3]],unpack(result[-1]))
    np.testing.assert_array_equal(all_bits[stock[3]:stock[3]+len(marker)],marker)
    return result,'edited '+str(sorted(edits))


def trial(s):
    p = ROOT/str(s)
    t,_,_,digest,[stock] = json.loads((p/'receiver').read_text())
    assert digest==(p/'ready').read_text()
    start = process_time()
    final,why = decide(s,stock)
    cpu = process_time()-start
    ref = (p/'reference').read_text()
    (a,x),(b,y) = [outcome(row,ref,t[8]) for row in (stock,final)]
    damage = [j for j,(u,v) in enumerate(zip(x,y)) if v>u]
    print(s,t[8],why,a+b,stock[3],sum(x),sum(y),'worse',damage,
          'python CPU',round(cpu,4),flush=True)
    return [a,b,sum(x),sum(y),damage,why,final==stock]


if __name__=='__main__':
    for s in (5350501,5351501,5370503,5360503):
        trial(s)
