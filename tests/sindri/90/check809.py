"""Require native and gain parity before comparing any 809 counterfactual."""
import sys
from check806 import (FRESH, changes, decode, marker, read, require,
                      rival, signed, backward)

ARMS = ('stock','double','double_quarter','quarter','quadruple')


def check(path,prior):
    for r,p,key in zip(read(path),read(prior),FRESH,strict=True):
        a = r['blocks'][7].pop('arms809')
        ref = p['blocks'][7].pop('trial')
        require(r==p and (r['task'],r['seed'])==key,'input drift')
        d = r['blocks'][7]['snapshot']
        old = d['emitted']
        truth = d['truth']
        before = changes(old,truth[:776])
        require(a[:2]==ref[1:] and a[0]==d['soft'][1260:1440],'806 parity')
        for name,v in zip(ARMS,a,strict=True):
            require(len(v)==180 and all(type(x)==int and -127<=x<=127 for x in v),'metrics')
            u = d['soft'][:1260]+v+d['soft'][1440:]
            out = decode(u)
            if name=='stock':
                require(out==old,'baseline')
            s = signed(u,truth)[1260:1440]
            cost,start,end,_ = backward(s)
            require(rival(s)==(cost,start,end),'margin')
            wrong = changes(out,truth[:776])
            print(r['seed'],r['task'].split('-')[-1],name,cost,
                  sum(j<624 for j in wrong),sum(624<=j<720 for j in wrong),
                  sum(j>=720 for j in wrong),len(wrong-before),int(marker(old)!=marker(out)))


if __name__=='__main__':
    check(*sys.argv[1:])
