# SPDX-License-Identifier: GPL-3.0-or-later
"""Distinguish list coverage from global winners across all 64 start states."""
from union604ap import Path,sys,np,RANKS,union,digits,rescore
from list514 import paths


def best(soft):
    a,b = soft.reshape(40,2).T/2
    scores = np.column_stack((a+b,a-b,-a+b,-a-b))
    pool,_,values = paths(scores,width=2)
    top = np.argsort(-values)[:2]
    assert values[top[0]]-values[top[1]]>1e-9
    return pool[top[0]]


def report(d):
    for seed,j in RANKS:
        for level in (-3,8):
            for i in range(2):
                with np.load(d/f'{seed}-{level}-{j}-{i}.npz',allow_pickle=False) as x:
                    corr,used,labels,bits = (x[k] for k in ('corr','used','labels','bits'))
                    np.testing.assert_array_equal(rescore(corr,used,labels),x['scores'])
                    whole = union(used)
                    original = best(x['scores'])
                    trial = best(rescore(corr,whole,labels))
                    clean = digits(bits[None])[0]
                    runs = [original,trial,best(rescore(corr,used,clean)),best(rescore(corr,whole,clean))]
                    print(seed,level,j,i,[int(np.count_nonzero(w!=bits)) for w in runs],flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
