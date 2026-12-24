# SPDX-License-Identifier: GPL-3.0-or-later
"""Test if both opposite training words independently favor the same candidate.
Cross-score all words with each training choice and inspect four-interval losses.
"""
import json
import numpy as np
from phase537 import CASES, WORK, targets, shifted
from drift537 import warped
from refit536 import fit, matrix, fixed


def test(z,words,v):
    a,b = v[:,[0,2]].argmax(0)
    if a==b:
        return
    assert b==v[:,1].argmax()
    print('distance',int(words[a]^words[b]).bit_count(),flush=True)
    for name,k in [('shared winner',a),('guarded winner',b)]:
        g = fit(z,words[k],4)
        scores = fixed(z,words,g)[:,1]
        y = z.y[1]
        def err(w):
            return abs(y-(matrix(z,w)*g[:,1].T).sum(1))**2
        delta = 1000*(err(words[a])-err(words[b]))/np.vdot(y,y).real
        groups = (z.start+np.arange(len(y)))//256
        folds = np.bincount(groups,weights=delta,minlength=10)
        np.testing.assert_allclose(folds.sum(),1000*(scores[b]-scores[a]),rtol=0,atol=1e-9)
        print(name,'B rank',1+int((scores>scores[b]+1e-10).sum()),
              'B over A',round(folds.sum(),3),'positive groups',int((folds>0).sum()),
              'worst deleted',round(folds.sum()-folds.max(),3),flush=True)


if __name__=='__main__':
    case = CASES[0]
    s = case[0]
    fits = json.loads((WORK/'drift.json').read_text())[str(s)]
    for i,z,words,band,freq,d,shifts in targets(case):
        for offset in shifts:
            data = np.load(WORK/f'{s}_{i}_{int(offset*8)}.npz')
            np.testing.assert_array_equal(data['words'],words)
            print(s,i,offset,flush=True)
            test(shifted(z,band,freq,d,offset),words,data['scores'])
        for side,model in enumerate(fits):
            data = np.load(WORK/f'drift_{s}_{i}_{side}.npz')
            np.testing.assert_array_equal(data['words'],words)
            print(s,i,'drift',side,flush=True)
            test(warped(z,band,freq,d,model['ratio'],model['offsets'][str(i)]),words,data['scores'])
