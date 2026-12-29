"""Compare all affected coded blocks with native release truth."""
from collections import Counter
import math
import sys

from onset811 import OFFSETS, CASES
from check810 import read, decode, changes, require, marker, replay


def paired(path,prior):
    for r,p,key in zip(read(path),read(prior),CASES,strict=True):
        b = r['blocks'][7]
        adaptive,fixed,db,truth = (b.pop(k) for k in ('onset811','fixed811','db811','truth811'))
        trial = p['blocks'][7].pop('taps810')
        d = p['blocks'][7]['snapshot']
        require((r['task'],r['seed'])==key and r==p,'810 identity')
        require(len(truth)==1920 and truth[:810]==d['truth'],'payload')
        require(len(db)==9 and all(len(v)==24 and all(map(math.isfinite,v)) for v in db),'SNR')
        require(len(adaptive)==len(fixed)==9 and all(len(u)==4320
                and all(type(x)==int and -127<=x<=127 for x in u) for u in adaptive+fixed),'soft')
        replay(d)
        require(adaptive[0]==fixed[0] and adaptive[0][:1620]==d['soft']
                and fixed[4][1260:1440]==trial[2]==trial[3],'810 parity')
        baseline = decode(adaptive[0])
        before = changes(baseline[:1920],truth)
        require(sorted(before)==[j for b in r['blocks'] for j in b['bits']]
                and marker(baseline)==1920 and baseline[:776]==d['emitted'],'rolling')
        yield r,adaptive,fixed,db,truth,before


def check(path,prior):
    stats = {offset:Counter() for offset in OFFSETS}
    for r,adaptive,fixed,db,truth,before in paired(path,prior):
        details = []
        for j,offset in enumerate(OFFSETS,1):
            n = (252+offset)//36
            u,v = adaptive[j],fixed[j]
            require(u[:180*n]==v[:180*n]==adaptive[0][:180*n] and db[j][:n]==db[0][:n],
                    'changed earlier inputs')
            bits = decode(u)
            alt = bits if u==v else decode(v)
            after = changes(bits[:1920],truth)
            other = changes(alt[:1920],truth)
            end = marker(bits)
            details.append((offset,len(after),len(after-before),len(other),end))
            if offset==0:
                print(r['seed'],r['task'],db[0][7],db[j][7],
                      sum(x!=y for x,y in zip(u[1260:1440],v[1260:1440])))
            stats[offset].update(old=len(before),errors=len(after),new=len(after-before),
                     earlier=sum(k<624 for k in after),later=sum(k>=720 for k in after),
                     gain=int(bool(before) and not after and end==1920),
                     loss=int(not before and (bool(after) or end!=1920)),
                     shifted=int(end!=1920),fixed_errors=len(other),fixed_new=len(other-before),
                     fixed_shifted=int(marker(alt)!=1920),different=len(after^other))
        print(r['seed'],r['task'].split('-')[-1],len(before),details)
    for off,c in stats.items():
        print(off,dict(c))
    return stats


if __name__=='__main__':
    check(*sys.argv[1:])
