# SPDX-License-Identifier: GPL-3.0-or-later
"""Lower bounds from perfectly known dibits on fixed competitor sets.
A rival sharing every forced dibit keeps its original score difference.
Re-training, waveform replacement and timing changes require other tests."""
from itertools import combinations
import numpy as np
from pairs521 import capture,read,projection,maxlog,payloads,fresh,count,targets
from rivals521 import same_start
from soft521 import inputs,rankings,native_scores
from list514 import digits


def matched(rows,exact):
    return [int.from_bytes(np.packbits(col).tobytes(),'big')
            for col in (rows==exact).T]


def intersect(masks,cols):
    common = masks[cols[0]]
    for k in cols[1:]:
        common &= masks[k]
    return common.bit_count()


def inspect(t,i):
    z,adj = capture(t,i)
    native = read(t,i)
    exact = z.d[-1]
    truth = np.roll(payloads(exact[None])[0].astype(int),-6)
    ll = maxlog(projection(native)[0])
    n = count(truth,ll.ravel())
    bits,_ = same_start(truth,ll,n)
    earlier = digits(bits[:-1])
    # Extend the observed list once for this oracle diagnostic only.
    v = inputs(z)
    if not np.any((v.d[:-1]==exact).all(1)):
        v.d = np.vstack([z.d,v.d[-1:]])
        v.N += 1
    scores = np.stack([*rankings(v,adj),native_scores(*native[2:],v.d[:-1])])
    index = np.flatnonzero((v.d[:-1]==exact).all(1)).item()
    delta = scores-scores[:,index,None]
    assert np.all((np.abs(delta)<1e-11).sum(1)==1)
    ahead = delta>1e-11
    stronger = v.d[:-1][ahead.any(0)]
    print(t[2],i,'refined and each rank',n,(ahead.sum(1)+1).tolist(),
          'union ahead',len(stronger),flush=True)
    state = matched(earlier,exact)
    final = matched(stronger,exact)
    for width in range(1,6):
        best_start,best_final = n,len(stronger)+1
        admitted = dominant = joint = 0
        examples = []
        tally = np.zeros(40,int)
        for cols in combinations(range(40),width):
            a = intersect(state,cols)
            b = intersect(final,cols)
            best_start = min(best_start,a)
            best_final = min(best_final,b)
            admitted += a<24
            dominant += b==0
            if a<24 and b==0:
                joint += 1
                tally[list(cols)] += 1
                if len(examples)<5:
                    examples.append(cols)
        print(width,'min ahead',best_start,best_final,'admit,lead,both',
              admitted,dominant,joint,examples,flush=True)
        if joint:
            print('common indices',np.flatnonzero(tally==joint).tolist())
            break
    if (t,i)==fresh[0]:
        for cols in [(38,),(15,28,38),(23,28,38)]:
            keep = (v.d[:-1,list(cols)]==exact[list(cols)]).all(1)
            print(cols,'forced ranks',intersect(state,cols)+1,
                  (ahead[:,keep].sum(1)+1).tolist())


if __name__=='__main__':
    for key,block in targets:
        inspect(key,block)
