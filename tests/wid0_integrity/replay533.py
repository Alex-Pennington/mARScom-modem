# SPDX-License-Identifier: GPL-3.0-or-later
"""Private WID 0 diagnostic. Original timing, tracking and parser.
Only a missing native delay can trigger a payload change."""
from pathlib import Path
from unittest.mock import patch
import os
import json
import numpy as np
import delay531
import lag531
import joint532
import map529
from passband533 import ROOT, CASES, CHECKS, evaluate, read
from trace529 import run
from gate530 import word, outcome
from verify529 import metrics
from verify532 import eligible, replay
from suffix532 import solve, inspect


def block(seed, i):
    data = np.fromfile(ROOT/str(seed)/f'stock.{i}',count=127)
    assert data[0]==i
    return data[:7], tuple(map(word,data[7:].astype(int).reshape(3,40)))


def collect(seed, lag, stock):
    path = ROOT/str(seed)
    t,order,noise,sha,_ = json.loads((path/'receiver').read_text())
    folder = lag531.dest if stock[2] else joint532.bank
    name = f'lag{lag}'
    prefix = folder/str(seed)/name
    prefix.parent.mkdir(exist_ok=True)
    ok = prefix.with_suffix('.ok')
    if not ok.exists():
        with patch.dict(os.environ,PAYLOAD524=str(seed),NOISE526=str(noise),SHIFT524='0',
                        LAG531=str(lag),LAG532=str(lag),BANK530=str(prefix),TRACE529=str(prefix)):
            digest,(_,_,[aux]),_ = run(t,order,path/'audio',True,folder/'probe')
        assert digest==sha and aux[:2]==stock[:2]
        if not stock[2] and aux[:5]!=stock[:5]:
            return None
        ok.write_text(sha)
    assert ok.read_text()==sha
    return prefix


def delivered(seed,stock,lag):
    indices = eligible(seed,stock)
    if not indices:
        return stock,'no complete target'
    prefix = collect(seed,lag,stock)
    edits = {}
    for i in indices:
        with patch.object(map529,'root',lag531.dest):
            z = map529.grid(seed,prefix.name,i)
        assert z.lag==lag
        native = np.fromfile(f'{prefix}.native.{i}',count=4)
        wide = np.fromfile(f'{prefix}.wide.{i}',count=6)
        old = block(seed,i)[1][2]
        assert int(native[0])==int(wide[0])==old
        other,parent = int(native[2]),int(wide[4])
        if parent in (old,other):
            continue
        score = lambda w: metrics(z,w)[3:]
        if np.min(score(parent)-np.maximum(score(old),score(other)))>1e-10:
            edits[i]=parent
    if len(edits)!=1:
        return stock,'no unique edit'
    out = replay(seed,stock,edits)
    return out,'delivered edit' if out!=stock else 'parser veto'


def missing(seed,stock,lag):
    i = stock[4]
    if i<1 or len(stock[-1])!=10*i or not (ROOT/str(seed)/f'stock.{i}').exists():
        return stock,'no complete prefix'
    meta,(a,b,c) = block(seed,i)
    if meta[5]>=.25 or a==b or b!=c:
        return stock,'not a weak stop'
    indices = [i]
    for j in range(i):
        header,passes = block(seed,j)
        if len(set(passes))==1:
            continue
        if j!=i-1 or not (.25<=header[5]<.32 and header[6]==1):
            return stock,'prefix veto'
        indices.insert(0,j)
    if collect(seed,lag,stock) is None:
        return stock,'auxiliary stop changed'
    opts = {j:solve(seed,j,lag) for j in indices}
    if any(not ok or wins<2 for _,_,ok,wins in opts.values()):
        return stock,'predictive veto'
    out,diffs = inspect(seed,opts)
    if not out[2] or out[3]!=4*len(out[-1]) or out[3]<40*(i+1):
        return stock,'parser veto'
    if diffs:
        return stock,'outside disagreement'
    return out,f'resumed {len(opts)}'


def trial(seed):
    p = ROOT/str(seed)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    out, reason = stock,'no WID lock'
    nominal = lag = None
    if all(stock[:2]) and (p/'stock.0').exists():
        if not (p/f'{seed}.pre').exists() and not (delay531.dest/f'{seed}.ok').exists():
            delay531.profile(seed)
        rec = read(seed)
        fit = evaluate(rec)
        nominal = fit['nominal']['accepted']
        lag = fit['blind']['accepted']
        if rec.delay:
            reason = 'native preserved'
        elif not lag:
            reason = 'preamble veto'
        else:
            out,reason = (delivered if stock[2] else missing)(seed,stock,lag)
    ref = (p/'reference').read_text()
    left,right = [outcome(r,ref,t[8]) for r in (stock,out)]
    print(seed,t[8],stock[:5],nominal,lag,reason,left,right,flush=True)
    return left,right,nominal,lag,reason


if __name__=='__main__':
    for seed in CASES+CHECKS:
        trial(seed)
