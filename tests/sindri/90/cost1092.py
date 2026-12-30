# SPDX-License-Identifier: GPL-3.0-or-later
"""Compare constrained prefix costs for the three jointly reverting positions."""
from older1090 import Path,sys,np,metrics,winners,observe
from commit1075 import forced,EDGES


def path_cost(v,word,j):
    edges = {(s,b):(t,x,y) for s,b,t,x,y in EDGES}
    state = total = 0
    for k in range(j+1):
        state,x,y = edges[state,(word>>k)&1]
        total += 2*(x*v[2*k]+y*v[2*k+1])
    return total


def check(v,h,i,bit):
    history = list(forced(v,i))
    assert len(history)==len(h)-i
    for j,c in enumerate(history,i):
        assert c[(h[j]>>i)&1]==min(c)
    points = (i+34,702,703,len(h)-1)
    for j in points:
        assert path_cost(v,h[j],j)==min(history[j-i])
    gaps = [c[1-bit]-c[bit] for c in history]
    turns = [(j,(x>0)-(x<0)) for j,x in enumerate(gaps,i)
             if j==i+34 or (j>i+34 and np.sign(x)!=np.sign(gaps[j-i-1]))]
    return [gaps[j-i] for j in points],turns


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        truth = int.from_bytes((folder/(key+'.cache')).read_bytes()[:240],'little')
        _,half = metrics(folder,folder,key,'.cache',True)
        for column in (0,1):
            v = np.clip(np.delete(half,column,axis=1).sum(1),-127,127).tolist()
            h = winners(v)
            a,b,_ = observe(v,1920)
            assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
            assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
            for i in (662,663,664):
                bit = (truth>>i)&1
                assert a[i]==bit and (b[i]!=bit)==(seed==9680101 and column==1)
                print(seed,column,i,*check(v,h,i,bit),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
