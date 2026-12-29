"""Evaluate the 825 ranking hypothesis without conditioning on a decoded path."""
import sys

from check813 import profile
from check802 import signed
from check824 import read, require, unpack, rank
from rank825 import scores
from hold826 import CASES


def validate(r,key):
    task,seed = key
    require((r['task'],r['seed'],r['label'])==(task,seed,'full'),'roster')
    b = r['blocks'][7]
    d = b['snapshot']
    profile(r,b['truth826'])
    rows,q = unpack(b)
    raw = [x for _,x,*_ in rows]
    combined = [min(127,max(-127,sum(raw[j:j+4]))) for j in range(0,720,4)]
    require(combined==signed(d['soft'],d['truth'])[1260:1440],'reconstruct')
    for m in ('whole','stream'):
        h = r[m]
        require(h['eom'] and h['sequence']==1 and h['n']==240,'shape')
        if task.endswith('pure'):
            require(h['ok'] and h['overlap_bit_errors']==0,'pure')
    return rows,q


def run(path):
    seen,truths,passed = set(),{},[0,0]
    for r,key in zip(read(path),CASES,strict=True):
        rows,q = validate(r,key)
        truth = r['blocks'][7]['truth826']
        require(truths.setdefault(r['seed'],truth)==truth and r['pcm'] not in seen,'pair')
        seen.add(r['pcm'])
        if key[0].endswith('pure'):
            continue
        arms = ([(i,x,z) for i,x,f,t,z in rows],scores(rows,q)['trailing'])
        for arm,obs in enumerate(arms):
            w,c,a,b = rank(obs,range(180))
            require(a[1] and b[1],'undefined')
            passed[arm] += int(a[2]>0.5 and b[2]>0.5)
            print(arm,w,c,720-w-c,a[:2],b[:2],round(float(a[2]),5),round(float(b[2]),5))
    require(len(seen)==12 and len(set(map(tuple,truths.values())))==2,'coverage')
    print('prior / trailing cells passing both',passed,'advance',passed[1]==6)


if __name__=='__main__':
    run(*sys.argv[1:])
