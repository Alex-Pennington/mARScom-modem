# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare two training sources on identical saved correlations, before recovery."""
from best604ap import Path,sys,np,RANKS,best,digits,union,rescore


def compare(corr,used,labels,scores):
    np.testing.assert_array_equal(rescore(corr,used,labels),scores)
    refined = digits(best(scores)[None])[0]
    mask = union(used)
    a,b = [best(rescore(corr,mask,x)) for x in (labels,refined)]
    return a,b,int((labels!=refined).sum())


def report(d):
    for seed,j in RANKS:
        for level in (-3,8):
            for i in range(2):
                with np.load(d/f'{seed}-{level}-{j}-{i}.npz',allow_pickle=False) as x:
                    a,b,diff = compare(x['corr'],x['used'],x['labels'],x['scores'])
                    bits = x['bits']
                    print(seed,level,j,i,diff,int((a!=b).sum()),
                          int((a!=bits).sum()),int((b!=bits).sum()),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
