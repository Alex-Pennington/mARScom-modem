# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribute the terminal trio difference to repeat columns and clipping."""
from held1034 import Path,sys,np,metrics,contrast,encode
from older1090 import winners,differences
from cost1092 import EDGES,path_cost,forced


def constrained(v,i,bit):
    paths = {0:(0,0)}
    for j,(u,w) in enumerate(zip(v[::2],v[1::2],strict=True)):
        nxt = {}
        for s,b,t,x,y in EDGES:
            if s not in paths or (i==j and b!=bit):
                continue
            cost,word = paths[s]
            value = cost+2*(x*u+y*w)
            if t not in nxt or value<nxt[t][0]:
                nxt[t] = value,word|(b<<j)
        paths = nxt
    best = min(paths,key=lambda s:(paths[s][0],s))
    cost,word = paths[best]
    assert cost==path_cost(v,word,j) and (word>>i)&1==bit
    return cost,word


def diagnose(v,truth,terminal,masked):
    j = len(v)//2-1
    ref = terminal^(7<<662)
    win = path_cost(v,terminal,j)
    assert win-path_cost(v,ref,j)==masked
    for i in range(662,665):
        cost,word = constrained(v,i,truth[i])
        c = list(forced(v,i))[-1]
        assert c[truth[i]]==cost and min(c)==win
        print('pin',i,'winner minus forced',win-cost,'forced minus truth',
              cost-path_cost(v,ref,j),'rival errors',differences(word,ref,j+1))


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        truth = [(raw[i//8]>>(i%8))&1 for i in range(1920)]
        other = truth.copy()
        for i in (662,663,664):
            other[i] ^= 1
        _,half = metrics(folder,folder,key,'.cache',True)
        margins = [contrast(other,truth,v) for v in half.T]
        ix = [j for j,(a,b) in enumerate(zip(encode(other),encode(truth),strict=True)) if a!=b]
        print(seed,ix,margins)
        for col in (1,0,None):
            rows = half if col is None else np.delete(half,col,axis=1)
            total = rows.sum(1)
            clip = np.clip(total,-127,127)
            gap = contrast(other,truth,total)
            assert gap==sum(x for i,x in enumerate(margins) if i!=col)
            masked = contrast(other,truth,clip)
            terminal = winners(clip.tolist())[-1]
            errors = [j for j,b in enumerate(truth) if (terminal>>j)&1!=b]
            print('omit',col,'raw clipped',gap,masked,'clipped positions',
                  [j for j in ix if total[j]!=clip[j]],'terminal errors',errors)
            if seed==9680101 and col==1:
                assert errors==[662,663,664]
                diagnose(clip.tolist(),truth,terminal,masked)
            elif seed==9680102 or col is None:
                assert not errors


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
