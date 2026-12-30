# SPDX-License-Identifier: GPL-3.0-or-later
"""Use only preceding or following neighbors on saved 604ax correlations."""
from source604ax import Path,sys,TARGETS,np,best,union,rescore,digits,measure


def one_side(corr,mask,labels,side):
    assert side in (-1,0,1)
    scores = np.zeros((40,4))
    for i in range(40):
        gain = np.zeros(mask.shape[1],complex)
        total = 0
        for j in range(max(0,i-8),min(40,i+9)):
            if j==i or side*(j-i)<0:
                continue
            w = 9-abs(i-j)
            gain += w*corr[j,:,labels[j]]
            total += w
        if total:
            for o in np.flatnonzero(mask[i]):
                scores[i] += (corr[i,o]*gain[o].conjugate()).real/total
    a,b,c,d = scores.T
    return np.column_stack((np.maximum(a,b)-np.maximum(c,d),
                            np.maximum(a,c)-np.maximum(b,d))).ravel()


def compare(corr,mask,teacher,target):
    labels = digits(teacher[None])[0]
    whole,left,right = [one_side(corr,mask,labels,s) for s in (0,-1,1)]
    np.testing.assert_array_equal(whole,rescore(corr,mask,labels))
    assert not left[:2].any() and not right[-2:].any()
    return [int((best(x)!=target).sum()) for x in (whole,left,right)]


def report(d):
    for seed,j in TARGETS.items():
        with np.load(d/f'{seed}.npz',allow_pickle=False) as r:
            corr,used,words,target = (r[k] for k in ('corr','used','words','target'))
        errors = measure(corr,used,words,target)
        original,reference = [compare(corr,union(used),t,target) for t in (words[0],target)]
        assert original[0]==errors[1] and reference[0]==errors[4]
        print(seed,j,original,reference,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
