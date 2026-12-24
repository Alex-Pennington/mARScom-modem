# SPDX-License-Identifier: GPL-3.0-or-later
"""Re-rank projected lists under two independent drift predictions."""
import json
from time import process_time
import numpy as np
from phase537 import targets, shifted, WORK, CASES
from drift537 import warped
from score537 import fixed, held, quadratic, refits, summarize


def scores(case):
    s = case[0]
    prediction = json.loads((WORK/'drift.json').read_text())[str(s)]
    if not prediction:
        return
    for i,z,words,band,freq,d,_ in targets(case):
        np.testing.assert_allclose(warped(z,band,freq,d,1,0).bank,
                                   shifted(z,band,freq,d,0).bank,rtol=0,atol=1e-12)
        for side,fit in enumerate(prediction):
            path = WORK/f'drift_{s}_{i}_{side}.npz'
            rate,offset = fit['ratio'],fit['offsets'][str(i)]
            if not path.exists():
                start = process_time()
                m = warped(z,band,freq,d,rate,offset)
                v = np.column_stack([fixed(m,words,held(m,4))[:,1],
                                     quadratic(m,words)[:,1],refits(m,words,4)[:,1]])
                cpu = process_time()-start
                assert np.isfinite(v).all()
                tmp = path.with_suffix('.tmp.npz')
                np.savez(tmp,words=words,scores=v,rate=rate,offset=offset,cpu=cpu)
                tmp.replace(path)
            data = np.load(path)
            np.testing.assert_array_equal(words,data['words'])
            assert data['rate']==rate and data['offset']==offset
            print(s,i,side,round(float(data['cpu']),2),end=' ')
            summarize(s,i,words,data['scores'])


if __name__=='__main__':
    for case in CASES:
        scores(case)
