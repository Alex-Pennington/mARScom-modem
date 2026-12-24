# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate hypothesis for a single stopped full word. Retain the prefix,
preamble, measured lag, pending, clean suffix and natural marker checks.
"""
from mix535 import entry,probe
from guarded541 import stock,sha256,propose
from consensus540 import root,estimate,grid,np
from gate530 import outcome
from pathlib import Path
import json


def decide(s,original):
    if original[2] or original[4]<3:
        return original,'existing' if original[2] else 'short'
    spec = entry(s,original)
    if isinstance(spec,str):
        return original,spec
    r,band,_,_ = spec
    i = original[4]
    z = grid(s,i,root,'stock')
    base = stock.block(s,i)[1]
    delay = estimate(r)[-1][2]
    pick,why = propose(z,base,lambda:(band,delay,r.frequency))
    if pick is None or pick in base:
        return original,'word '+why
    out,reason = probe(s,original,{i:pick})
    p = root/str(s)
    saved = Path('mix535')/str(i)/str(s)
    for j in range(i+1):
        assert (p/f'stock.{j}').read_bytes()==(saved/f'resume.{j}').read_bytes()
    if reason!='clean':
        return original,'suffix '+str(reason)
    assert out[2] and out[3]>=40*(i+1) and out[3]==4*len(out[-1])
    assert out[4]>=i+2 and out[6]==0
    # Pending word has to be confirmed by a following strong block.
    assert np.fromfile(saved/f'resume.{i+1}',count=7)[5]>=.25
    return out,'one'


def trial(s):
    p = root/str(s)
    t,_,_,digest,[original] = json.loads((p/'receiver').read_text())
    assert digest==(p/'ready').read_text()==sha256((p/'audio').read_bytes()).hexdigest()
    out,why = decide(s,original)
    ref = (p/'reference').read_text()
    labels = [outcome(x,ref,t[8])[0] for x in (original,out)]
    print(s,why,*labels,'blocks',original[4],out[4],'endpoint',out[3],flush=True)
    return labels+[why,original==out]


if __name__=='__main__':
    assert trial(5410503)==['M','E','one',False]
    for seed in (5410502,5410504):
        assert trial(seed)==['M','M','prefix',True]
    assert trial(5410501)==['W','W','existing',True]
