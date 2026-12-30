# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute one nine-error rival to individual coded sites on saved metrics."""
from joint1094 import Path,sys,metrics,np,winners,path_cost,delta

NINE = {649,651,655,656,659,660,661,665,668}


def critical(parts):
    gap = int(parts.sum())
    assert gap<0
    return np.flatnonzero(gap-parts>=0).tolist()


def evaluate(v,raw):
    data = v.tolist()
    h = winners(data)
    ref = (h[-1]>>1920)<<1920 | int.from_bytes(raw,'little')
    cost = lambda x:path_cost(data,x,len(h)-1)
    errors = [j for j in range(1920) if (ref^h[-1])>>j&1]
    return cost(h[-1])-cost(ref),errors


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        truth = [(raw[i//8]>>(i%8))&1 for i in range(1920)]
        diff = delta(truth,NINE)
        _,half = metrics(folder,folder,key,'.cache',True)
        for col in (0,None):
            rows = half[:,1:] if col==0 else half
            v = np.clip(rows.sum(1),-127,127)
            parts = 2*diff*v[:len(diff)]
            win,errors = evaluate(v,raw)
            print(seed,col,'pair',int(parts.sum()),'winner',win,errors)
            if seed==9680101 and col==0:
                assert set(errors)==NINE and win==parts.sum()==-30
                sites = critical(parts)
                print('sites',np.flatnonzero(diff).tolist())
                print('costs',parts[diff!=0].tolist())
            else:
                assert win==0 and not errors
            for i in sites:
                changed = v.copy()
                changed[i] = 0
                gap = int(parts.sum()-parts[i])
                new,wrong = evaluate(changed,raw)
                assert new<=min(gap,0)
                print(i,gap,new,wrong,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
