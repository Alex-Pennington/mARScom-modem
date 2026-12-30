# SPDX-License-Identifier: GPL-3.0-or-later
"""Check rolling decisions separately from terminal erasure results."""
from site1096 import Path,sys,np,metrics,NINE,delta,critical
from older1090 import winners,observe


def decisions(v,truth):
    h = winners(v)
    a,b,_ = observe(v,1920)
    assert len(a)==len(b)==len(truth)==1920
    assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
    assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
    return [{i for i,x in enumerate(bits) if x!=truth[i]} for bits in (a,b)]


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
            old,end = decisions(v.tolist(),truth)
            if seed==9680101 and col==0:
                sites = critical(parts)
                assert old==end==NINE and sites==[1301,1306,1309,1330,1339,1341,1349]
            else:
                assert not old and not end
            for i in sites:
                changed = v.copy()
                changed[i] = 0
                rolling,late = decisions(changed.tolist(),truth)
                assert not late
                print(seed,col,i,int(parts.sum()-parts[i]),
                      sorted(old&rolling),sorted(rolling-old),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
