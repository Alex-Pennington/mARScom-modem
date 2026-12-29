"""Certify an obstruction to shared monotone soft maps before repeat addition."""
import sys
from check683 import branches
from check685 import load, orient, require, witness
from repeats685 import WRONG, EXACT


# Relative information-bit flips, starting at 630, and integer multipliers.
PATHS = [
    (16, (6,7,8,9,12,14,16,20,21,22,23,24,25,26,28,31,32,33,34,35,38)),
    (6, (4,5,8,9,10,12,14,15,17,21,22,23,26,31,32,33,38,40,42,46,47,
         50,51,52,53,54,55,57,58,59,61,62,63,65,67,68,69,70,72,73,77,80)),
    (19, (33,35,36,37,38,39,40,42,43,44,46,50,51,52,57,58,61)),
]


def cohort(path):
    data = []
    for r, groups in load(path):
        key = r['task'], r['seed']
        if key in WRONG + EXACT:
            sign = orient([1]*180, set(r['blocks'][7]['bits']))
            data.append([[s*x for x in row] for s,row in zip(sign,groups,strict=True)])
    require(len(data)==13 and WRONG[6][1]==6760102, 'roster')
    return data


def changed(bits):
    require(tuple(sorted(set(bits)))==bits and 0<=bits[0]<=bits[-1]<=83, 'indices')
    state = 0
    indices = []
    for j in range(90):
        state,a,b = branches(state, int(j in bits))
        require(bool(state)==(bits[0]<=j<bits[-1]+6), 'excursion')
        indices.extend(2*j+k for k,v in enumerate((a,b)) if v)
    flags = orient([1]*180, {630+j for j in bits})
    require(indices==[j for j,v in enumerate(flags) if v<0], 're-encode')
    return indices


def certify(groups):
    total = [0]*128
    for n,bits in PATHS:
        values = [x for j in changed(bits) for x in groups[j]]
        row = [sum(int(x>=k)-int(x<=-k) for x in values) for k in range(1,129)]
        require(n>0 and sum(row)==sum(values), 'threshold expansion')
        total = [a+n*b for a,b in zip(total,row,strict=True)]
        print(n, sum(values), max(map(abs,values)))
    require(max(total[:106])==-7 and not any(total[106:]), 'certificate')
    print('thresholds 1-106',min(total),max(total[:106]),'107-128 all zero')


def check(path):
    data = cohort(path)
    certify(data[6])
    for name,f in [('linear',lambda x:x),('sign',lambda x:(x>0)-(x<0)),
                   ('square',lambda x:x*abs(x))]:
        costs = []
        for groups in data:
            u = [sum(map(f,row)) for row in groups]
            cost,bits,_ = witness(u)
            require(sum(u[i] for i in changed(bits))==cost, 'cost')
            costs.append(cost)
        print(name, costs[:10], costs[10:])


if __name__=='__main__':
    check(sys.argv[1])
