# SPDX-License-Identifier: GPL-3.0-or-later
"""Check deletions, then separately measure single-addition coverage."""
from source604ax import Path,sys,np,measure,trained,TARGETS,union


def masks(used):
    full = union(used)
    if full[0].sum()<2:
        return
    for i in np.flatnonzero(full[0]):
        m = full.copy()
        m[:,i] = False
        assert np.all(m.sum(1)==full.sum(1)-1)
        yield m


def additions(used):
    full = union(used)
    for i in np.flatnonzero(~full[0]):
        m = full.copy()
        m[:,i] = True
        assert np.all(m.sum(1)==full.sum(1)+1)
        yield m


def report(folder):
    for seed,j in TARGETS.items():
        with np.load(folder/f'{seed}.npz',allow_pickle=False) as f:
            corr,used,words,truth = (f[k] for k in ('corr','used','words','target'))
        base = measure(corr,used,words,truth)
        assert np.all((corr!=0).any(axis=(0,2)))
        print(seed,j,base[1],base[4],np.flatnonzero(union(used)[0]),flush=True)
        for method in (masks,additions):
            trials = list(method(used))
            counts = [sum(np.array_equal(trained(corr,m,t),truth) for m in trials)
                      for t in (words[0],truth)]
            print(method.__name__,len(trials),counts,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
