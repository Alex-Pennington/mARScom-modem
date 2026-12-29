"""Measure constrained bit gaps after each observation and a causal replay prefix."""
from pathlib import Path
from random import Random
import sys

from check689 import EDGES
from cross853 import cases, TARGET
from unmarked850 import bits, load_core, changes, require, decode
from margin845 import margins


def gaps(u,truth):
    # One trellis for each forced target bit. Use a finite-state dictionary
    # so unreachable states never enter the minimum or the cost difference.
    rows = [{0:0},{0:0}]
    out = {}
    for j,(x,y) in enumerate(zip(u[::2],u[1::2],strict=True)):
        for arm,cost in enumerate(rows):
            nxt = {}
            for s,d,a,b,z in EDGES:
                if s not in cost or (j==TARGET and z!=(truth^arm)):
                    continue
                v = cost[s]+x*a+y*b
                if d not in nxt or v<nxt[d]:
                    nxt[d] = v
            rows[arm] = nxt
        if j>=TARGET+34:
            out[j+1-TARGET] = min(rows[1].values())-min(rows[0].values())
    require([out[35],out[36],out[max(out)]]==margins(u,TARGET,truth),'cost')
    return out


def inspect(core,r):
    p,soft = r['p'],r['soft']
    truth = bits(Random(r['seed']).randbytes(269))
    u = [v for s in soft for v in core.combine(list(zip(p,s,strict=True)))]
    costs = gaps(u,truth[TARGET])
    transitions = [(d,c) for d,c in costs.items()
                   if d==35 or (c>0)-(c<0)!=(costs[d-1]>0)-(costs[d-1]<0)]
    # Feed 12 is unavailable. All replay windows 0..9 use only feeds 1..11.
    # The last iteration appends a blank block without attempting a repair.
    replay,actions,_ = core.replay(soft[:11]+[[0]*720],p)
    require(all(k==9 and not prior for k,_,_,_,_,prior in actions),'window')
    native = decode(u[:3960])
    require(native==bits(bytes.fromhex(r['paths']['stream']))[:1946],'stock')
    edited = u[:3960]
    if actions:
        (_,lo,hi,_,_,_), = actions
        edited = u[:3240]+core.combine(core.window(soft[9],soft[10],p),lo,hi)
    early = decode(edited)
    require(len(early)==1946 and replay[:1946]==early,'causal')
    bad,after = [changes(x,truth[:1946]) for x in (native,early)]
    require(int(r['records'][9][8])==1946 and r['records'][9][6]=='1','timing')
    print(r['seed'],r['sigma'],r['label'],transitions,'gap at release',costs[181],
          'errors',len(bad),len(after),'changed',len(changes(native,early)),flush=True)
    require(not after and native[:1616]==early[:1616] and core.marker(early)<0,'release')
    require((not actions)==(r['label']=='dip'),'control')


if __name__=='__main__':
    core = load_core(Path(sys.argv[1]).resolve())
    for row in cases(Path(sys.argv[2]),Path(sys.argv[3])):
        inspect(core,row)
