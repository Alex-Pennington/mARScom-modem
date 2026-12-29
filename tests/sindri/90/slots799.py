"""Four independent monotone repeat curves shared across 150S observations."""
import sys
from shape798 import cohort, changed, require, witness, WRONG

# Truth-informed fit to 6760102 only, (threshold, increment) by repeat.
FIT = [
    [(56,1594),(82,2677)],
    [(24,514),(52,4662)],
    [(3,445),(21,1007),(57,3214),(63,32)],
    [(20,2194),(66,10203)],
]

# Index in WRONG, positive multiplier, information difference (bit 0 = 630).
RIVALS = [
    (5, 51, 0x2b22ef5aef50000),
    (6, 12, 0x4e784e63680),
    (2, 247, 0x246c8c0),
    (6, 19, 0x9f9827eb6471c4e63c0),
    (2, 116, 0x2600000),
    (0, 10, 0x4bbf304c5df9824646),
    (5, 106, 0x7a000),
    (6, 4, 0xd76550954a82a11c270),
    (0, 36, 0x4c5df98254e6),
    (2, 6, 0x1b65df8b4000000),
    (0, 2, 0xd1bba),
    (5, 6, 0x91a0),
    (6, 96, 0x98ba36d2a730),
    (0, 41, 0x6a000),
    (6, 25, 0x9f9827eb2ef3f30fd40),
]


def apply(x,curve):
    return sum(n*((x>=k)-(x<=-k)) for k,n in curve)


def transfer(data):
    require(all(1<=k<=128 and n>0 for curve in FIT for k,n in curve), 'map')
    costs = []
    for groups in data:
        u = [sum(apply(x,c) for x,c in zip(row,FIT,strict=True)) for row in groups]
        cost,bits,_ = witness(u)
        require(cost==sum(u[j] for j in changed(bits)), 'cost')
        costs.append(cost)
    require(costs[6]==80 and max(costs[:6]+costs[7:])<0, 'fit')
    print('wrong', costs[:10], 'exact', costs[10:])


def certify(data):
    require([WRONG[i][1] for i in (0,2,5,6)]==[6700101,6770101,6750102,6760102], 'cases')
    total = [[0]*128 for _ in range(4)]
    for i,n,mask in RIVALS:
        require(i in (0,2,5,6) and n>0 and 0<mask<1<<84, 'witness')
        indices = changed(tuple(j for j in range(84) if mask>>j & 1))
        for slot,counts in enumerate(total):
            values = [data[i][j][slot] for j in indices]
            for k in range(1,129):
                counts[k-1] += n*sum((x>=k)-(x<=-k) for x in values)
    for i,(counts,limit) in enumerate(zip(total,[83,106,93,82],strict=True)):
        require(max(counts[:limit])<0 and not any(counts[limit:]), 'combined rival')
        print(i,limit,min(counts),max(counts[:limit]))


if __name__=='__main__':
    rows = cohort(sys.argv[1])
    transfer(rows)
    certify(rows)
