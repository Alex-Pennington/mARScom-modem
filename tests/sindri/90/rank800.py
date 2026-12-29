"""Rank repeat observations by magnitude, pooling ranks within each tie."""
import sys
from shape798 import cohort, changed, require, witness, WRONG


def ranked(row):
    # Scale by lcm(1,2,3,4) so every tie average is exact.
    vals = []
    for k in sorted(set(map(abs,row))):
        ties = [x for x in row if abs(x)==k]
        vals.extend([sum(ties)*(12//len(ties))]*len(ties))
    require(sum(vals)==12*sum(row), 'pool')
    return vals


def score(groups,w):
    u = [sum(a*b for a,b in zip(row,w,strict=True)) for row in groups]
    cost,bits,_ = witness(u)
    indices = changed(bits)
    v = [sum(groups[i][k] for i in indices) for k in range(4)]
    require(sum(a*b for a,b in zip(v,w,strict=True))==cost, 'cost')
    return cost,v


def check(path):
    data = cohort(path)
    require(WRONG[6][1]==6760102, 'case')
    z = list(map(ranked,data[6]))
    a,b = [score(z,w)[1] for w in [(1,1,1,1),(2,0,1,1)]]
    total = [x+y for x,y in zip(a,b,strict=True)]
    require(max(total)<0, 'inconclusive')
    print(a,b,total)
    for w in [(1,1,1,1),(1,1,1,0),(0,0,0,1),(2,0,1,1)]:
        costs = [score(list(map(ranked,g)),w)[0] for g in data]
        print(w, costs[:10], costs[10:])

    # Disagreement is invariant to the truth sign. Mark first, then score
    # against the changed positions of the minimum uncapped truth rival.
    for part in (data[:10],data[10:]):
        counts = []
        for groups in part:
            marked = {j for j,r in enumerate(groups) if min(r)<0<max(r)}
            u = list(map(sum,groups))
            cost,bits,_ = witness(u)
            rival = set(changed(bits))
            require(sum(u[j] for j in rival)==cost, 'rival')
            counts.append((len(marked),len(rival & marked),len(rival)))
        print(counts, tuple(map(sum,zip(*counts))))


if __name__=='__main__':
    check(sys.argv[1])
