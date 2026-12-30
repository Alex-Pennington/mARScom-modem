# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the complete winning prefixes on both sides of the 694 reversal."""
from transitions1098 import Path,sys,np,metrics,winners,forced,path_cost,differences


def inputs(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        _,half = metrics(folder,folder,key,'.cache',True)
        for site in (None,1306,1339,1349):
            v = np.clip(half[:,1:].sum(1),-127,127)
            if site is not None:
                v[site] = 0
            yield seed,site,v.tolist(),int.from_bytes(raw,'little')


def check(v,truth):
    v = v[:2*696]
    h = winners(v)
    assert len(h)==696
    gap = {}
    for i in (649,660):
        bit = (truth>>i)&1
        gap[i] = []
        for j,c in enumerate(forced(v,i),i):
            if j in (694,695):
                assert c[(h[j]>>i)&1]==min(c)==path_cost(v,h[j],j)
                gap[i].append(c[1-bit]-c[bit])
    errors = [differences(h[j],truth,j+1) for j in (694,695)]
    delta = differences(h[694],h[695],695)
    assert set(delta)==(set(errors[0])^set(errors[1]))-{695}
    return gap,errors,delta,[x for x in delta if x<=660]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    for seed,site,v,truth in inputs(Path(sys.argv[1])):
        print(seed,site,*check(v,truth),flush=True)
