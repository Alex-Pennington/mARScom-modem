# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-selection explanatory contrasts only. Keep references out of decisions.
Cross clean and noisy training with clean and noisy test samples on fixed words.
Positive sign favors truth. Normalize all cells by original noisy grid energy.
"""
from influence540 import reconstruct, matrix, shadow, S, grid, np, Path, redraw, reference
from consensus540 import receiver
from phase537 import shifted

CASES = [(S,3,None),(S,3,5401002),(5370503,4,None),(5370503,4,5402004)]


def cross(z,w,r,clean):
    x = matrix(z,w)
    coords = z.start+np.arange(len(clean))
    obs = np.stack([clean,z.y[1]],axis=1)
    sums = np.zeros((2,2))
    for j in range(40):
        a,b = 64*j,64*j+64
        train = ((coords<a-z.guard)|(coords>=b+z.guard))&(coords>=a-r*64)&(coords<b+r*64)
        test = (coords>=a)&(coords<b)
        g,_,rank,_ = np.linalg.lstsq(x[train],obs[train],rcond=None)
        assert rank==2
        pred = x[test]@g
        sums += (abs(pred[:,:,None]-obs[test,None,:])**2).sum(0)
    return sums*1000/np.vdot(obs[:,1],obs[:,1]).real


def test(s,i,seed):
    if seed is None:
        z,_,band,d,f = receiver(s,i)
        models = z,shifted(z,band,f,d,0)
        path = shadow/f'{s}_{i}.npz'
    else:
        models = reconstruct(s,i,seed,False)
        path = redraw/f'{s}_{i}_{seed}.npz'
    clean = grid(s,i,shadow if s==S else Path('noise537'),'part0').y[1]
    with np.load(path) as row:
        v,words = row['loss'].sum(2),row['words']
    # Same rival in all four comparisons. First native short-window leader.
    k = v[0].argmin()
    rival = words[k]
    truth = reference(s,i)
    assert rival!=truth
    print(s,i,seed,'rival errors',int(rival^truth).bit_count(),'truth listed',truth in words)
    for j,z in enumerate(models):
        for l,r in enumerate((3,5)):
            a = cross(z,rival,r,clean)
            b = cross(z,truth,r,clean)
            np.testing.assert_allclose(a[1,1],v[2*j+l,k],rtol=0,atol=1e-7)
            if truth in words:
                np.testing.assert_allclose(b[1,1],v[2*j+l,words==truth].item(),rtol=0,atol=1e-7)
            print(j,r,'CC CN NC NN',np.round((a-b).ravel(),4))


if __name__=='__main__':
    for case in CASES:
        test(*case)
