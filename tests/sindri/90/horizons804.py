"""Enumerate candidate paths using only information already available at release."""
import sys

from check802 import replay, signed, require, read, backward, rival, CASES
from fresh803 import FRESH


def examine(r):
    d = r['blocks'][7]['snapshot']
    w = replay(d)
    old,truth = d['emitted'],d['truth']
    require(old[:624]==truth[:624], 'prior errors')
    mask = (1<<624)-1
    prior = sum(b<<j for j,b in enumerate(old[:624]))
    def snapshot(h):
        return [w[h]>>j&1 for j in range(624,720)]
    def rolling(depth):
        return [w[j+depth-1]>>j&1 for j in range(624,720)]
    require(rolling(35)==old[624:720] and snapshot(809)==d['full'][624:720], 'endpoints')
    # Single traces must honor prior bits. Rolling substitutes only this
    # record, never re-emitting past bytes. No exit or marker veto here.
    one = {h:snapshot(h) for h in range(719,810) if w[h]&mask==prior}
    rolls = {k:rolling(k) for k in range(35,92)}
    def wrong(seq):
        return {j for j,x in enumerate(seq,624) if x!=truth[j]}
    def stats(group):
        counts = [len(wrong(s)) for s in group.values()]
        return len(counts),min(counts),counts.count(0)
    fixed = set.intersection(*(wrong(s) for s in [*one.values(),*rolls.values()]))
    u = signed(d['soft'],truth)[1260:1440]
    c,lo,hi,bits = backward(u)
    require((c,lo,hi)==rival(u), 'metric')
    print(r['seed'],r['task'].split('-')[-1],stats(one),stats(rolls),
          sorted(fixed),c,630+lo,630+hi)
    return {h for h,s in one.items() if not wrong(s)}, {k for k,s in rolls.items() if not wrong(s)}


def run(path,cases):
    a,b = set(range(719,810)),set(range(35,92))
    for r,key in zip(read(path),cases,strict=True):
        require((r['task'],r['seed'])==key, 'roster')
        x,y = examine(r)
        a &= x
        b &= y
    print('common exact choices',len(a),len(b))


if __name__=='__main__':
    run(sys.argv[1],CASES)
    run(sys.argv[2],FRESH)
