# SPDX-License-Identifier: GPL-3.0-or-later
"""Post hoc test. Ignore central timing, require both raw searches
plus whitened original-list rank at both neighboring estimates to
choose the same word. Reject a single block-level deterioration."""
from compare515 import np, inputs, shift, offsets, existing, expanded, digits, rank, previous, history, controls
from miss515 import first, last, load
from cross513 import fit, original, grid, first as training, apply
from time import thread_time

def select(view,adj,W):
    bank=shift(view)
    ks=offsets(view,adj,bank)
    votes=[]
    for k in ks[1:]:
        A=bank(k)
        idx,s=existing(view,A)
        bits,v=expanded(view,A,k,adj,bank)
        white,_,_=rank(view,A,lambda a:apply(a,W))
        same=np.array_equal(view.d[idx],digits(bits[None])[0])
        votes.append((idx,bool(same and (v==v.max()).sum()==1),int(white.argmax())))
    win=votes[0][0]
    return votes,win if all(a==win and b and c==win for a,b,c in votes) else None

def audit(z,adj,W):
    start=thread_time()
    votes,win=select(inputs(z),adj,W)
    elapsed=thread_time()-start
    chosen=z.ini if win is None else win
    print(z.key[0],z.key[2],z.key[4],int(z.errors[z.ini]),
          [(int(z.errors[a]),b,int(z.errors[c])) for a,b,c in votes],
          'keep' if win is None else 'vote',int(z.errors[chosen]),round(elapsed,4),flush=True)

if __name__=='__main__':
    W=fit(original(grid(training))[:8])
    for t in (last,first,*history,*controls):
        for i in range(t[4],t[5]+1 if t not in history else t[4]+1):
            audit(*load(t,i),W)
    for n in (5137003,5138004,5143002):audit(*previous(n),W)
