# SPDX-License-Identifier: GPL-3.0-or-later
"""Remove each list once at fixed scores. Never remove native passes."""
from control540 import OUT as control, np, reference, examine
from redraw540 import OUT as redraw
from consensus540 import score, receiver, OUT as shadow


def inspect(row,truth):
    full = examine(row,truth)[0]=='accepted'
    count = np.zeros(5,int)
    for q in range(6):
        lists = np.delete(row['pools'],q,axis=0)
        words = np.unique(np.r_[lists.ravel(),row['base']])
        idx = np.searchsorted(row['words'],words)
        assert np.array_equal(row['words'][idx],words)
        loss = row['loss'][:,idx]
        best = loss.sum(2).argmin(1)
        if len(set(best))>1:
            continue
        k = best[0]
        delta = np.delete(loss-loss[:,k:k+1],k,axis=1)
        if (delta.sum(2)-np.maximum(0,delta.max(2))).min()<=1e-7:
            continue
        w = words[k]
        wrong = truth is None or w!=truth
        both = all(any(w in pool for j,pool in enumerate(row['pools']) if j!=q and j//3==family)
                   for family in (0,1))
        count += [1,int(not full),int(wrong),int(wrong and both),int(w!=row['base'][-1] and not both)]
        if wrong:
            print('wrong',q,'both',both,'native',w==row['base'][-1])
    return count


if __name__=='__main__':
    for folder in (shadow,redraw,control/'0',control/'1'):
        total = np.zeros(5,int)
        for p in sorted(folder.glob('*.npz')):
            s,i,*_ = map(int,p.stem.split('_'))
            with np.load(p) as row:
                counts = inspect(row,None if folder==control/'1' else reference(s,i))
            if counts[1] or counts[4]:
                print(p.stem,counts)
            total += counts
        print(folder,total)
    s,i = 5390504,3
    data = {k:np.asarray(v) for k,v in score(*receiver(s,i)).items()}
    print(s,i,inspect(data,reference(s,i)))
