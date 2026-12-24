# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate path admission and sample timing. Reuse private receiver captures."""
import sys
import json
import numpy as np
from unittest.mock import patch
from gate530 import (archive, fresh, read, root, word, grid, candidates, changed,
                     fit524, support, replay, outcome, unpack)
from verify529 import metrics
from close524 import heldout


def folds(seed):
    with patch.object(fit524,'root',root/str(seed)):
        d,_,chips,y = fit524.read(seed)
    k,single,dual = fit524.basis(chips,d)
    v = y[:,k]
    base = heldout(v,single)[:,1]
    other = heldout(v,dual)[:,1]
    return (base-other)/(abs(v)**2).sum()


def clocks(seed,i,trace,end):
    # Each reference block must be entirely payload and unchanged between
    # passes. Use its own tracked clock as the origin of the three offsets.
    offsets = []
    for j in (i-1,i+1):
        if j<0 or (j+1)*40>end:
            continue
        bits = trace[:,40*j:40*(j+1)]
        if np.all(bits==bits[2]):
            scores = metrics(grid(seed,'stock',j),word(bits[2])).reshape(2,3)
            if np.any(np.sort(scores,axis=1)[:,2]-np.sort(scores,axis=1)[:,1]<=1e-10):
                return []
            offsets.extend(scores.argmax(1).tolist())
    return offsets


def decide(seed,i,traces,end):
    stock,initial,wide,parents = candidates(seed,i,traces)
    pool = sorted({stock,initial,wide,*map(int,parents)})
    z = grid(seed,'stock',i)
    scores = np.stack([metrics(z,w)[3:] for w in pool])
    order = np.argsort(-scores,axis=0)
    top = order[0]
    winners = [pool[k] for k in top]
    margins = scores[top,np.arange(3)]-scores[order[1],np.arange(3)]
    offsets = clocks(seed,i,traces['stock'],end)
    pick = stock
    if min(margins)>1e-10:
        if len(set(winners))==1:
            pick = winners[0]
        elif len(set(offsets))==1 and winners.count(winners[offsets[0]])==2:
            pick = winners[offsets[0]]
    return stock,pick,wide,winners,margins,offsets


def test(seed):
    _,[stock],traces = read(seed)
    blocks = changed(seed,stock,traces)
    if not blocks:
        return
    gains = folds(seed)
    original = support(seed)[1]
    edits,diagnostics = {},[]
    for i in blocks:
        old,pick,wide,winners,margins,offsets = decide(seed,i,traces,stock[3])
        if pick!=old and min(gains)>0:
            edits[i] = old,pick
        diagnostics.append((i,wide,winners,margins,offsets))
    out = replay(seed,stock,edits)
    path = root/str(seed)
    mode = json.loads((path/'receiver').read_text())[0][8]
    label = (path/'reference').read_text()
    print(seed,'folds',np.round(gains*1000,3),'admit',bool(min(original)>0),
          bool(min(gains)>0),'edits',list(edits),outcome(stock,label,mode),outcome(out,label,mode),flush=True)
    for i,wide,winners,margins,offsets in diagnostics:
        ref = unpack(label)[40*i:40*i+40]
        if len(ref)!=40:
            continue
        truth = word(ref)
        native = np.fromfile(path/f'bank.native.{i}').reshape(-1,2)
        nearest = min(int(w^truth).bit_count() for w in native[2:10,0].astype(int))
        errors = [int(w^truth).bit_count() for w in [wide,*winners]]
        print(seed,i,'native listed',truth in native[2:,0],'distance',nearest,
              'wide and timing errors',errors,'margins',np.round(margins*1000,3),
              'adjacent offsets',np.asarray(offsets)-1,flush=True)


if __name__=='__main__':
    for args in [*archive(),*fresh()]:
        test(args[2])
    for seed in range(5301201,5301207):
        test(seed)
