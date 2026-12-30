# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Rank truth in its own start state with perfect training."""
from source604ax import Path,sys,TARGETS,np,measure,union,digits,rescore
from missing520 import count


def report(d):
    for seed,j in TARGETS.items():
        with np.load(d/f'{seed}.npz',allow_pickle=False) as record:
            corr,used,words,target = (record[k] for k in ('corr','used','words','target'))
        errors = measure(corr,used,words,target)
        labels = digits(target[None])[0]
        ranks = [count(target,rescore(corr,mask,labels)) for mask in (union(used),used)]
        for rank,n in zip(ranks,errors[-2:]):
            assert n or rank==1
        print(seed,j,errors[-2:],ranks,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
