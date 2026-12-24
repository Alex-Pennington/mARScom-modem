# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline WID 0 weak-stop intervention. Fail closed on a disputed suffix.
Use two earlier clock fits, fixed lists and guarded cross-prediction.
"""
from pathlib import Path
import json
import os
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from phase537 import PhaseBoundary, grid, passes, root, freeze, union, WORK, trace
from drift537 import measure, clock, warped, LENGTH
from clock537 import run
from mix535 import entry, marker, decode, unpack, outcome
from refit536 import fit, matrix, fixed, held, quadratic, refits, EPS


def check(model,words,v):
    indexes = v.argmax(0)
    a,b,c = indexes
    if b!=c or np.min(v[b,1:]-np.delete(v[:,1:],b,axis=0).max(0))<=EPS or min(v[b,1:])<=0:
        return None
    if a!=b:
        y = model.y[1]
        groups = (model.start+np.arange(len(y)))//256
        for k in (a,b):
            g = fit(model,words[k],4)
            scores = fixed(model,words,g)[:,1]
            if scores[b]-np.delete(scores,b).max()<=EPS:
                return None
            def err(w):
                return abs(y-(matrix(model,w)*g[:,1].T).sum(1))**2
            delta = (err(words[a])-err(words[b]))/np.vdot(y,y).real
            folds = np.bincount(groups,weights=delta,minlength=10)
            if folds.sum()-folds.max()<=EPS:
                return None
    return int(words[b])


def select(s,i,folder,prefix,r,band,pair,phase,fits,offsets,reuse=False):
    z = grid(s,i,folder,prefix)
    base = passes(s,i,folder,prefix)
    words = union(z,base,band,r.frequency,pair)
    picks = []
    for side,prediction in enumerate(fits):
        ratio = prediction['ratio']
        m = warped(z,band,r.frequency,phase['delay'],ratio,offsets[side])
        if reuse:
            saved = np.load(WORK/f'drift_{s}_{i}_{side}.npz')
            np.testing.assert_array_equal(words,saved['words'])
            assert ratio==saved['rate'] and abs(offsets[side]-saved['offset'])<1e-9
            v = saved['scores']
        else:
            v = np.column_stack([fixed(m,words,held(m,4))[:,1],quadratic(m,words)[:,1],
                                 refits(m,words,4)[:,1]])
        picks.append(check(m,words,v))
    return picks[0] if picks[0]==picks[1] else None


def intervene(seed,stock,reuse=False):
    s = seed
    i = stock[4]
    if stock[2] or i<3:
        return stock,'existing delivery' if stock[2] else 'short history'
    p = root/str(s)
    if not (p/f'stock.{i}').exists():
        return stock,'no weak trace'
    if not np.fromfile(p/f'stock.{i}',count=2)[1]:
        return stock,'no lag'
    spec = entry(s,stock)
    if isinstance(spec,str):
        return stock,spec
    r,band,pair,_ = spec
    case = (s,i-1,(i,),None)
    try:
        phase = freeze(case)
    except PhaseBoundary as exc:
        print('phase boundary',exc,flush=True)
        return stock,'phase boundary'
    fits = measure(case,phase)
    if not fits or min(x['improvement'] for x in fits)<=0:
        return stock,'clock validation'
    shifts = [x['offsets'][str(i)] for x in fits]
    first = select(s,i,root,'stock',r,band,pair,phase,fits,shifts,reuse)
    if first is None:
        return stock,'first rank'
    edits = {i:first}
    t,order,noise,digest,_ = json.loads((p/'receiver').read_text())
    env = dict(PAYLOAD524=str(s),NOISE526=str(noise),SHIFT524='0')
    env[f'WEAK532_{i}'] = '1'
    env[f'VERIFY530_{i}'] = str(passes(s,i,root,'stock')[2])
    own_tau = trace(s,None)
    original = None
    for stage in range(2):
        env.update({f'PATCH530_{j}':str(w) for j,w in edits.items()})
        with TemporaryDirectory(dir=WORK) as temp:
            folder = Path(temp)
            base = folder/str(s)
            base.mkdir()
            with patch.dict(os.environ,**env,TRACE529=str(base/'resume')):
                sha,(_,_,[out]),logs = run(t,order,p/'audio',True,WORK/'probe')
            assert sha==digest and out[:2]==stock[:2]
            assert [int(x.split()[1]) for x in logs if x.startswith('patch530 ')]==list(edits)
            if not out[2] or out[3]<40*(max(edits)+1) or out[3]!=4*len(out[-1]):
                return stock,'no full endpoint'
            tau = [float(x.split()[2]) for x in logs if x.startswith('clock537 ')]
            assert tau[:i+1]==own_tau[:i+1]
            if original is not None:
                assert original==out[:8]
            bits,conflicts = [],[]
            for j in range(out[4]):
                raw = passes(s,j,folder,'resume')
                if j<=i:
                    assert raw==passes(s,j,root,'stock')
                if j not in edits and len(set(raw))>1:
                    conflicts.append(j)
                bits.extend(decode(edits.get(j,raw[2])))
            end = out[3]
            np.testing.assert_array_equal(bits[:end],unpack(out[-1]))
            np.testing.assert_array_equal(bits[end:end+32],marker)
            if not conflicts:
                return out,'paired' if stage else 'one'
            if stage or conflicts!=[i+1] or end<40*(i+2):
                return stock,'outside dispute'
            j = i+1
            h = np.fromfile(base/f'resume.{j}',count=7)
            if h[5]<.25 or h[1]!=r.delay:
                return stock,'suffix quality'
            next_offsets = [offset+LENGTH*(clock(s)/f['ratio']-1)+(tau[j]-tau[i])/f['ratio']
                            for offset,f in zip(shifts,fits)]
            second = select(s,j,folder,'resume',r,band,pair,phase,fits,next_offsets,reuse)
            if second is None:
                return stock,'second rank'
            original = out[:8]
            env[f'VERIFY530_{j}'] = str(passes(s,j,folder,'resume')[2])
            edits[j] = second
    raise AssertionError('unexpected replay state')


def trial(s,reuse=False):
    p = root/str(s)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    out,reason = intervene(s,stock,reuse)
    ref = (p/'reference').read_text()
    labels = [outcome(x,ref,t[8])[0] for x in (stock,out)]
    print(s,reason,stock[4],*labels,out[3],flush=True)
    return reason,labels


if __name__=='__main__':
    for seed in (5310204,5350502,5360502,5360503,5351501):
        trial(seed,True)
