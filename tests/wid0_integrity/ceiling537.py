# SPDX-License-Identifier: GPL-3.0-or-later
"""Oracle sensitivity. Hold gains from clean training fixed on noisy data.
The truth-augmented list and the clean samples are unavailable at reception.
"""
import numpy as np
from noise537 import DEST, WORK, grid, read, root, BANDS, warped, freeze, word, unpack
from refit536 import fit, fixed, held


def audit():
    s = 5370503
    phase = freeze((s,2,(3,4),None))
    r = read(s)
    for i in (3,4):
        truth = word(unpack((root/str(s)/'reference').read_text())[40*i:40*(i+1)])
        z = grid(s,i,root,'stock')
        clean,noise = [grid(s,i,DEST,f'part{j}').y[1] for j in (0,1)]
        np.testing.assert_allclose(clean+noise,z.y[1],rtol=0,atol=1e-12)
        for side in (0,1):
            data = np.load(WORK/f'reverse_{s}_{i}_{side}.npz')
            words = np.unique(np.r_[data['words'],truth])
            m = warped(z,BANDS[phase['band']],r.frequency,phase['delay'],
                       float(data['ratio']),float(data['offset']))
            m.y = np.stack([clean,clean+.5*noise,z.y[1]])
            for label,g in [('clean mean',held(m,4)),('clean truth',fit(m,truth,4))]:
                scores = fixed(m,words,np.repeat(g[:,0:1],3,axis=1))
                a = scores[words==truth][0]
                gap = 1000*(a-scores[words!=truth].max(0))
                # Scores use the same gain fit at every noise scale.
                # For the strongest full-noise rival, unnormalize and verify
                # that the pairwise difference is affine in noise amplitude.
                rival = np.where(words==truth,-np.inf,scores[:,2]).argmax()
                delta = (a-scores[rival])*(abs(m.y)**2).sum(1)
                np.testing.assert_allclose(delta[1],.5*(delta[0]+delta[2]),rtol=0,atol=1e-9)
                print(i,side,label,'rank',1+(scores>a+1e-10).sum(0),
                      'gap',np.round(gap,3),'rival errors',int(truth^words[rival]).bit_count(),
                      'tie amplitude',round(float(delta[0]/(delta[0]-delta[2])),4)
                      if delta[2]<0<delta[0] else None,flush=True)


if __name__=='__main__':
    audit()
