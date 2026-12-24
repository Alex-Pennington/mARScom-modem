# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Challenge marker530 timing on isolated pass disagreements.
Use stock or refined EOM only. No changes to marker, payload or parser."""
from trace529 import root, marker, np, unpack
from map529 import read,grid,word
from verify529 import metrics
from clock530 import ranking
from gate530 import support
from neighbor530 import folds
import bypass529


def inspect(seed):
    sha,[stock],trace = read(seed)
    a,b,c = trace['stock']
    if not all(stock[:2]) or len(b)<120:
        return
    hits = np.flatnonzero((np.lib.stride_tricks.sliding_window_view(b,32)==marker).all(1))
    if not stock[2] and not len(hits):
        return
    end = stock[3] if stock[2] else int(hits[0])
    if end%8:
        return
    def bits(k):
        return slice(40*k,40*k+40)
    def stable(k):
        return (trace['stock'][:,bits(k)]==c[bits(k)]).all()
    for i in range(1,end//40-1):
        if np.array_equal(a[bits(i)],b[bits(i)]) or not stable(i-1) or not stable(i+1):
            continue
        z = grid(seed,'stock',i)
        if not z.lag:
            continue
        bank = root/str(seed)/f'bank.wide.{i}'
        if not bank.exists():
            ok = bypass529.dest/f'{seed}.ok'
            if not ok.exists():
                bypass529.bank(seed)
            assert ok.read_text()==sha
            bank = bypass529.dest/f'{seed}.{i}'
            if not bank.exists():
                print(seed,i,'no body',flush=True)
                continue
        body = int(np.fromfile(bank,count=4)[2])
        scores = sum(metrics(grid(seed,'stock',k),word(c[bits(k)]))
                     for k in (i-1,i+1)).reshape(2,3)
        t,u = scores.argmax(1)
        agree = t==u and np.all(np.diff(np.sort(scores)[:,-2:])>1e-10)
        states,v = ranking(z,body)
        winners = states[v.argmax(0)]
        pick = winners[t] if agree else body
        guard = min(support(seed)[1])>0 and min(folds(seed))>0
        ref = unpack((root/str(seed)/'reference').read_text())
        assert len(ref)==end
        truth = word(ref[bits(i)])
        errs = [int(w^truth).bit_count() for w in [word(c[bits(i)]),body,*winners,pick]]
        print(seed,i,'EOM',stock[2],'guard',bool(guard),'clocks',t-1,u-1,'agree',bool(agree),
              'body available',truth in states,'stock wide minus center plus choice',errs,flush=True)


if __name__=='__main__':
    for path in sorted(root.glob('*/ready')):
        seed = int(path.parent.name)
        if seed<=5302208:
            inspect(seed)
