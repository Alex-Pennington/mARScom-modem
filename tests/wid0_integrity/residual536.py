# SPDX-License-Identifier: GPL-3.0-or-later
"""Test residual phase sensitivity at one preamble-selected spacing.
A shifted bank preserves the observational guard and gain time coordinate.
"""
from copy import copy
from timing536 import (np, read, estimate, context, BANDS, block, grid, ROOT,
                       union, translate, held, fixed, word, unpack, EPS)


def challenge(s,i):
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    if s in (5360502,5360503):
        band,pair,base,z = BANDS[b],(-11,-10),block(s,i)[1],grid(s,i,ROOT,'stock')
    else:
        _,band,pair,_,base,_,z,_ = context(s,i)
    words = union(z,base,band,r.frequency,pair)
    results = []
    for shift in (-.25,.25):
        for j in range(3):
            phase = copy(z)
            phase.start += (j-1+shift)/2
            m = translate(phase,band,r.frequency,d)
            m.start = z.start
            gains = held(m,4)
            m.y = z.y[j:j+1]
            results.append(fixed(m,words,gains[:,j:j+1])[:,0])
    v = np.stack(results,axis=1)
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*(i+1)])
    best = words[v.argmax(0)]
    print(s,i,d,len(words),'winner errors',[int(w^truth).bit_count() for w in best],
          'stable',len(set(best))==1,'truth in list',truth in words,flush=True)
    if truth in words:
        gap = v[words==truth][0]-v[words!=truth].max(0)
        print('margin',np.round(1000*gap,3),flush=True)


if __name__=='__main__':
    for case in [(5360502,9),(5360503,2),(5350502,5),(5350503,5),(5302203,2),
                 (5350501,4),(5350501,5),(5351501,7),(5351501,8),
                 (5300401,1),(5310204,3)]:
        challenge(*case)
