"""Test all common positive symmetric caps on one fixed path contrast."""
import sys

from repeats822 import CASES
from rival821 import run, read, minimum, encode, require, changes


def cap(x,k):
    return max(-k,min(k,x))


def check(path,center,prior):
    run(center,prior)
    old = {r['pcm']:r for r in read(center)+read(prior) if r['seed']==8120104}
    require(len(old)==6,'inputs')
    t, = [r for r in old.values() if r['task'].endswith('late-noise')]
    origin = t['blocks'][7]['snapshot']
    truth = encode(origin['truth'])
    support = sorted(i-1260 for i in changes(encode(origin['full']),truth))
    require(len(support)==12 and 0<=min(support)<=max(support)<180,'support')
    for r,key in zip(read(path),CASES,strict=True):
        require((r['task'],r['seed'])==key,'case')
        p = old.pop(r['pcm'])
        b = r['blocks'][7]
        raw = b.pop('raw822')
        pb = p['blocks'][7]
        for name in ('truth813','truth811','onset811','fixed811','db811'):
            pb.pop(name,None)
        require(r==p and len(raw)==720 and all(abs(x)<=128 for x in raw),'baseline')
        signs = [1-2*v for v in truth[1260:1440]]
        groups = [[x*signs[i] for x in raw[4*i:4*i+4]] for i in range(180)]
        sums = list(map(sum,groups))
        soft = b['snapshot']['soft'][1260:1440]
        require([cap(x,127) for x in sums]==[x*y for x,y in zip(signs,soft,strict=True)],
                'native sum')
        terms = [sums[i] for i in support]
        knots = sorted(set(abs(x) for x in terms if x))
        values = [(sum(cap(x,k) for x in terms),k) for k in knots]
        require(values[-1][0]==sum(terms),'unclipped')
        native = sum(cap(x,127) for x in terms)
        slots = [sum(groups[i][j] for i in support) for j in range(4)]
        require(sum(slots)==sum(terms),'slots')
        print(key[0],native,sum(terms),minimum(sums)[0],min(values),max(values),slots)
        if key[0].endswith('late-noise'):
            print('terms',terms,'knots',values)
            print('negative repeats',[(i,sum(x<0 for x in groups[i])) for i in support])
    require(not old,'coverage')


if __name__=='__main__':
    check(*sys.argv[1:])
