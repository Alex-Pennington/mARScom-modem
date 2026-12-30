# SPDX-License-Identifier: GPL-3.0-or-later
"""Test whether the two terminal competitors have additive costs."""
from repeat1093 import Path,sys,metrics,np,encode,winners,path_cost

FIVE = {647,648,649,653,656}
THREE = {662,663,664}


def delta(truth,positions):
    other = [b^int(i in positions) for i,b in enumerate(truth)]
    return np.array(list(encode(other)),dtype=np.int64)-np.array(list(encode(truth)),dtype=np.int64)


def interaction(a,b,c,v):
    common = np.flatnonzero((a!=0)&(b!=0))
    assert np.array_equal(a[common],b[common]) and not c[common].any()
    gaps = [int(2*(d@v[:len(d)])) for d in (a,b,c)]
    cross = int(-4*(a[common]@v[common]))
    assert gaps[0]+gaps[1]+cross==gaps[2]
    return gaps,cross


def report(folder):
    for seed in (9680101,9680102):
        key = f'{seed}-0'
        raw = (folder/(key+'.cache')).read_bytes()[:240]
        truth = [(raw[i//8]>>(i%8))&1 for i in range(1920)]
        a,b,c = [delta(truth,p) for p in (FIVE,THREE,FIVE|THREE)]
        common = np.flatnonzero((a!=0)&(b!=0))
        _,half = metrics(folder,folder,key,'.cache',True)
        print(seed,'shared',common.tolist(),'repeat metrics',half[common].tolist())
        for col in (1,0,None):
            rows = half if col is None else np.delete(half,col,axis=1)
            v = np.clip(rows.sum(1),-127,127)
            gaps,cross = interaction(a,b,c,v)
            h = winners(v.tolist())
            ref = (h[-1]>>1920)<<1920 | int.from_bytes(raw,'little')
            def cost(x):
                return path_cost(v.tolist(),x,len(h)-1)
            win = cost(h[-1])-cost(ref)
            for positions,gap in zip((FIVE,THREE,FIVE|THREE),gaps,strict=True):
                assert cost(ref^sum(1<<i for i in positions))-cost(ref)==gap>=win
            print('omit',col,gaps,'interaction',cross,'winner',win)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
