# SPDX-License-Identifier: GPL-3.0-or-later
"""Exploratory alternative. Train the local fit on only the outer three
intervals of a five-interval flank. Require the same stable winner under
both templates, as for 539. Reject if either fragile rival passes, any
accepted control is lost, or the original six-error dispute is unresolved.
No selection of a second radius. Do not apply to the parser.
"""
from copy import copy
from influence540 import CASES, reconstruct, losses, np, shadow, S, reference
from consensus540 import receiver
from phase537 import shifted


def test(s,i,seed,folder,noise):
    if seed is None:
        z,_,band,d,f = receiver(s,i)
        models = z,shifted(z,band,f,d,0)
        path = shadow/f'{s}_{i}.npz'
    else:
        models = reconstruct(s,i,seed,noise)
        path = folder/f'{s}_{i}_{seed}.npz'
    with np.load(path) as row:
        words = row['words']
    scores = []
    for model in models:
        test = copy(model)
        test.guard = 128
        scores.append(losses(test,words,5))
    best = [v.sum(1).argmin() for v in scores]
    leads = []
    for k,v in zip(best,scores):
        delta = np.delete(v,k,axis=0)-v[k]
        leads.append((delta.sum(1)-np.maximum(0,delta.max(1))).min())
    take = len(set(best))==1 and min(leads)>1e-7
    errors = None if noise else [int(words[k]^reference(s,i)).bit_count() for k in best]
    print(s,i,seed,'accept',take,'errors',errors,'stable leads',np.round(leads,3),flush=True)


if __name__=='__main__':
    test(S,3,None,None,False)
    for case in CASES:
        test(*case)
