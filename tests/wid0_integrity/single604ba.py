# SPDX-License-Identifier: GPL-3.0-or-later
"""Displace the center finger with each singleton, without truth-based selection."""
from source604ax import Path,sys,np,measure,trained,TARGETS


def proposals(corr,used,words):
    for i in range(used.shape[1]):
        mask = np.zeros_like(used,dtype=bool)
        mask[:,i] = True
        yield tuple(trained(corr,mask,t) for t in words[:2])


def grade(choices,target):
    exact = [[],[]]
    both,wrong = [],[]
    for i,(a,b) in enumerate(choices):
        for k,w in enumerate((a,b)):
            if np.array_equal(w,target):
                exact[k].append(i)
        if np.array_equal(a,b):
            (both if np.array_equal(a,target) else wrong).append(i)
    return *exact,both,wrong


def report(folder):
    for seed,j in TARGETS.items():
        with np.load(folder/f'{seed}.npz',allow_pickle=False) as f:
            corr,used,words,truth = (f[k] for k in ('corr','used','words','target'))
        measure(corr,used,words,truth)
        choices = list(proposals(corr,used,words))
        assert len(choices)==15
        if used.any(0).sum()==1:
            np.testing.assert_array_equal(choices[7],words[2:4])
        print(seed,j,*grade(choices,truth),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
