# SPDX-License-Identifier: GPL-3.0-or-later
"""Hold original score observations fixed. Replace gain-training samples only.
Reuse existing innovation controls as a mechanism check, never for delivery.
"""
from split540 import S, shadow, redraw, receiver, reconstruct, reference, np
from audit525 import matrix

CASES = [(S,3,None,5401001),(5370503,4,5402004,5402001)]


def compare(m,w,train_obs):
    x = matrix(m,w)
    coords = m.start+np.arange(len(x))
    out = np.zeros(train_obs.shape[1])
    for j in range(40):
        a,b = 64*j,64*j+64
        train = ((coords<a-m.guard)|(coords>=b+m.guard))&(coords>=a-192)&(coords<b+192)
        test = (coords>=a)&(coords<b)
        g,_,rank,_ = np.linalg.lstsq(x[train],train_obs[train],rcond=None)
        assert rank==2
        out += (abs(x[test]@g-m.y[1,test,None])**2).sum(0)
    return out*1000/np.vdot(m.y[1],m.y[1]).real


def test(s,i,seed,first):
    z = receiver(s,i)[0] if seed is None else reconstruct(s,i,seed,False)[0]
    path = shadow/f'{s}_{i}.npz' if seed is None else redraw/f'{s}_{i}_{seed}.npz'
    with np.load(path) as row:
        v,words = row['loss'][0].sum(1),row['words']
    rival = words[v.argmin()]
    truth = reference(s,i)
    seeds = [k for q in (first,first+3000) for k in range(q,q+4) if k!=seed]
    y = np.stack([z.y[1]]+[reconstruct(s,i,k,False)[0].y[1] for k in seeds],axis=1)
    a = compare(z,rival,y)
    b = compare(z,truth,y)
    np.testing.assert_allclose(a[0],v.min(),rtol=0,atol=1e-7)
    print(s,i,seed,'native 3 same then different gain-training draws',np.round(a-b,4))


if __name__=='__main__':
    for case in CASES:
        test(*case)
