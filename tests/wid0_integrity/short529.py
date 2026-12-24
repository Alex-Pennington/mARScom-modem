# SPDX-License-Identifier: GPL-3.0-or-later
"""Block-level falsification on existing captures. No endpoint inference."""
import audit525
from adjacent529 import dest,grid,root,unpack,word,metrics,np
from copy import copy
import sys


def choose(z,stock,initial,wide,parents):
    pool = sorted({stock,initial,wide,*map(int,parents)})
    scores = np.stack([metrics(z,w)[3:] for w in pool])
    if sys.argv[1:] == ['both']:
        def direct(w):
            q = copy(z)
            x = audit525.matrix(z,w)
            values = []
            for j in range(3):
                q.y = np.roll(z.y,1-j,axis=0)
                values.append(-audit525.validate(q,x,1).sum())
            return values
        scores = np.column_stack((scores,np.stack([direct(w) for w in pool])))
    order = np.argsort(-scores,axis=0)
    top = order[0]
    if len(pool)<2 or len(set(top))!=1:
        return stock
    margin = scores[top[0]]-scores[order[1],np.arange(scores.shape[1])]
    return pool[top[0]] if min(margin)>1e-10 else stock


def report(seed,i,stock,choice,ref):
    if ref<0:
        return
    print(seed,i,int(stock^ref).bit_count(),int(choice^ref).bit_count(),int(stock!=choice),flush=True)


if __name__=='__main__':
    for seed,i in [(5291602,1),(5291603,7),(5291603,8)]:
        native,wide = [np.fromfile(dest/f'{seed}.{kind}.{i}').reshape(-1,2)
                       for kind in ['native','wide']]
        stock = int(native[1,0])
        pick = choose(grid(seed,'stock',i),stock,int(wide[0,0]),int(wide[1,0]),wide[2:10,0])
        bits = unpack((root/str(seed)/'reference').read_text())[40*i:40*i+40]
        report(seed,i,stock,pick,word(bits))
    for path in sorted(audit525.root.glob('*.3')):
        seed,i,_ = map(int,path.name.split('.'))
        if seed>5270603:
            continue
        z = audit525.read(seed,i)
        pick = choose(z,z.stock,z.initial,z.union,z.full[11:19])
        report(seed,i,z.stock,pick,z.truth)
