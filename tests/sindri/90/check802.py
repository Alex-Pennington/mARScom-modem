"""Reconstruct changing per-bit survivors and compare a single release-time path."""
import sys
from check683 import branches, read, require, rival
from verify683 import A, B, backward
from survivor802 import CASES


def signed(soft,bits):
    return [v*(-1 if sum(bits[t-k] for k in taps if t>=k)%2 else 1)
            for t in range(len(bits)) for taps,v in zip((A,B),soft[2*t:2*t+2],strict=True)]


def replay(d):
    inf = 1000000
    metrics = [0]+[inf]*63
    paths = [0]*64
    winners = []
    removed = 0
    for t in range(810):
        x,y = d['soft'][2*t:2*t+2]
        costs = [inf]*64
        history = [0]*64
        for s,m in enumerate(metrics):
            if m==inf:
                continue
            for bit in (0,1):
                dst,a,b = branches(s,bit)
                c = m+254+(2*a-1)*x+(2*b-1)*y
                if c<costs[dst]:
                    history[dst] = paths[s] | (bit<<t)
                    costs[dst] = c
        low = min(costs)
        if low>10000:
            costs = [v-low if v<inf else v for v in costs]
            removed += low
        require(costs==d['metrics'][64*t:64*(t+1)], 'state metrics')
        metrics,paths = costs,history
        winners.append(paths[costs.index(min(costs))])
    require([p>>(t-34)&1 for t,p in enumerate(winners) if t>=34]==d['emitted'], 'rolling')
    require([winners[-1]>>t&1 for t in range(810)]==d['full'], 'coherent')
    require(810*254-sum(signed(d['soft'],d['full']))==removed+min(metrics), 'metric')
    return winners


def errors(bits,truth):
    return [i for i,v in enumerate(bits) if v!=truth[i]]


def check(r):
    b = r['blocks'][7]
    d = b.pop('snapshot')
    winners = replay(d)
    truth = d['truth']
    err = errors(d['emitted'],truth)
    require(err==b['bits'] and not r['blocks'][8]['bits'], 'lookahead truth')
    require(all(630<=j<=713 for j in err), 'boundary')
    emitted = signed(d['soft'],d['emitted'])[1260:]
    require(b['signed']==emitted, 'trace')
    ref = signed(d['soft'],truth)[1260:1552]
    delta = sum(ref)-sum(emitted)
    require(delta%2==0, 'half cost')
    margins = []
    for u in (ref[:180],ref,emitted):
        c,start,end,path = backward(u)
        require((c,start,end)==rival(u), 'two searches')
        margins.append(c)
    print(r['seed'],err,delta//2,margins,'full errors',errors(d['full'],truth))
    for j in err:
        t = j+34
        wrong = [k for k in range(t,810) if (winners[k]>>j&1)!=truth[j]]
        print(j,t,wrong[-1]+1,[i for i in range(t+1) if (winners[t]>>i&1)!=truth[i]])


def main(path,old):
    rows = read(path)
    saved = {r['pcm']:r for r in read(old)}
    for r,(task,seed) in zip(rows,CASES,strict=True):
        require((r['task'],r['seed'])==(task,seed), 'case')
        check(r)
        prior = saved[r['pcm']]
        prior['blocks'][7].pop('repeats')
        require(prior==r,'prior trace')


if __name__=='__main__':
    main(*sys.argv[1:])
