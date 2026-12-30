# SPDX-License-Identifier: GPL-3.0-or-later
"""Trace the two rolling releases shared by three terminally exact contrasts."""
from early1097 import Path,sys,np,metrics,winners,observe
from cost1092 import forced,path_cost
from switch1087 import differences


def check(v,truth):
    h = winners(v)
    a,b,_ = observe(v,1920)
    assert all(x==(h[i+34]>>i)&1 for i,x in enumerate(a))
    assert all(x==(h[-1]>>i)&1 for i,x in enumerate(b))
    for i in (649,660):
        bit = (truth>>i)&1
        c = list(forced(v,i))
        assert all(cost[(h[j]>>i)&1]==min(cost) for j,cost in enumerate(c,i))
        assert min(c[34])==path_cost(v,h[i+34],i+34)
        last = max((j for j in range(i+34,len(h)) if (h[j]>>i)&1!=bit),default=None)
        print(i,'gap',c[34][1-bit]-c[34][bit],'last',last,
              'errors at release',differences(h[i+34],truth,i+35))
    print('changed through first release',differences(h[683],h[694],684))


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        _,half = metrics(folder,folder,key,'.cache',True)
        for site in (None,1306,1339,1349):
            v = np.clip(half[:,1:].sum(1),-127,127)
            if site is not None:
                v[site] = 0
            print(seed,site,flush=True)
            check(v.tolist(),int.from_bytes(raw,'little'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
