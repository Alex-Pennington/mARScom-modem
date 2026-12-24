# SPDX-License-Identifier: GPL-3.0-or-later
"""Exploratory pruning of the cached predictive vote, after inspecting ranks.
Use the best unedited parent instead of the entire eight-parent shortlist."""
from time import process_time
from gate530 import (np, root, read, changed, candidates, grid, word, unpack,
                     choose, support)
from neighbor530 import folds


def test(seed):
    _,[stock],traces = read(seed)
    blocks = changed(seed,stock,traces)
    if not blocks:
        return []
    allow = min(support(seed)[1])>0
    nested = min(folds(seed))>0
    times = []
    for i in blocks:
        old,initial,wide,parents = candidates(seed,i,traces)
        z = grid(seed,'stock',i)
        full = choose(z,old,initial,wide,parents)
        start = process_time()
        four = choose(z,old,initial,wide,parents[:1])
        elapsed = process_time()-start
        # Keep the native receiver intact. Remove only expanded local flips.
        parent = choose(z,old,initial,int(parents[0]),[])
        three = choose(z,old,initial,wide,[])
        sizes = len({old,initial,wide,*parents}),len({old,initial,wide,parents[0]})
        ref = unpack((root/str(seed)/'reference').read_text())[40*i:40*i+40]
        if len(ref)!=40:
            continue
        truth = word(ref)
        errors = [int(truth^w).bit_count() for w in (old,full,four,parent,three)]
        print(seed,i,allow,nested,sizes,errors,'parent matches full',parent==full,
              'four matches full',four==full,flush=True)
        times.append(1000*elapsed)
    return times


if __name__=='__main__':
    times = []
    for p in sorted(root.glob('*/ready')):
        seed = int(p.parent.name)
        if seed<=5302208:
            times.extend(test(seed))
    print('blocks',len(times),'median four CPU ms',np.median(times))
