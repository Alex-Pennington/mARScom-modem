"""Score 806 against the same 803 inputs. No altered output is delivered."""
import sys

from check689 import decode, changes
from check694 import marker
from check802 import signed, rival, backward, read, require
from fresh803 import FRESH
from list805 import histogram


def score(r,trial):
    d = r['blocks'][7]['snapshot']
    old = d['emitted']
    truth = d['truth']
    before = changes(old,truth[:776])
    require(len(trial)==3 and trial[1]==d['soft'][1260:1440], 'unity')
    for gain,v in zip((0.5,1,2),trial,strict=True):
        u = d['soft'][:1260]+v+d['soft'][1440:]
        out = decode(u)
        if gain==1:
            require(out==old,'rolling baseline')
        ref = signed(u,truth)[1260:1440]
        cost,start,end,_ = backward(ref)
        require(rival(ref)==(cost,start,end),'margin')
        h = histogram(ref)
        wrong = changes(out,truth[:776])
        print(r['seed'],r['task'].split('-')[-1],gain,cost,h.total()-h[0]+1,
              sum(j<624 for j in wrong),sum(624<=j<720 for j in wrong),
              sum(j>=720 for j in wrong),len(wrong-before),int(marker(old)!=marker(out)))


def check(path,prior):
    for r,p,key in zip(read(path),read(prior),FRESH,strict=True):
        trial = r['blocks'][7].pop('trial')
        require(r==p and (r['task'],r['seed'])==key,'baseline drift')
        score(r,trial)


if __name__=='__main__':
    check(*sys.argv[1:])
