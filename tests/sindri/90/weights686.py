"""Exact certificates for uncapped linear repeat weighting on the 685 trace."""
import sys
from check685 import load, orient, require, witness
from check683 import branches
from repeats685 import WRONG, EXACT

EQUAL = (1,1,1,1)
# Search directions select rival paths. Multipliers combine their cost
# vectors. Neither is a choice of weights for a deployed receiver.
CONFLICTS = {
    6700101: [(3,EQUAL), (4,(142971,146619,250234,460175)),
              (9,(267534,256571,101843,374052)), (5,(322202,79717,221721,376360))],
    6770101: [(10,EQUAL), (1,(434602,0,0,565398))],
    6760102: [(8,EQUAL), (1,(0,0,0,1))],
}
# Truth-selected examples of positive margins, indexed as in repeats685.
FITS = {1:(10,10,5,7), 3:EQUAL, 4:(7,6,10,8), 5:(100,35,78,56),
        7:EQUAL, 8:(8,1,10,5), 9:(2,2,10,9)}


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def score(groups,weights):
    u = [dot(g,weights) for g in groups]
    cost,bits,flags = witness(u)
    # Re-encode the actual input difference from zero state. Confirm
    # closure, coded positions and all four cost components independently.
    state = 0
    sums = [0]*4
    for j in range(90):
        state,a,b = branches(state,int(j in bits))
        for k,toggle in enumerate((a,b)):
            i = 2*j+k
            require(flags[i]==1-2*toggle,'encoder')
            if toggle:
                sums = [x+y for x,y in zip(sums,groups[i],strict=True)]
    require(state==0 and dot(sums,weights)==cost,'metric')
    return cost,sums


def check(path):
    data = []
    for r,g in load(path):
        key = (r['task'],r['seed'])
        if key not in WRONG+EXACT:
            continue  # Sparse event crosses this boundary.
        b = r['blocks'][7]
        sign = orient([1]*180,set(b['bits']))
        data.append([[s*x for x in row] for s,row in zip(sign,g,strict=True)])
    require(len(data)==13,'roster')
    for i,(_,seed) in enumerate(WRONG):
        if seed in CONFLICTS:
            sums = [0]*4
            for n,w in CONFLICTS[seed]:
                cost,v = score(data[i],w)
                require(n>0 and cost<0,'witness')
                sums = [x+n*y for x,y in zip(sums,v,strict=True)]
            require(max(sums)<0,'inconclusive')
            print(seed,'contradiction',sums)
        else:
            w = FITS[i]
            margins = [score(g,w)[0] for g in data]
            require(margins[i]>0,'fit')
            print(seed,WRONG[i][0].split('/')[-1],w,margins[i],
                  [j for j in FITS if margins[j]<=0],margins[10:])


if __name__=='__main__':
    check(sys.argv[1])
