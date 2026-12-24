# SPDX-License-Identifier: GPL-3.0-or-later
"""Attribution only. Separate the training labels, gain observations
and evaluated observations during native refined list generation."""
import numpy as np
from clean519 import get_clean, build, root, weights
from vote520 import gain, capture, read, payloads
from gate516 import digits
from list514 import paths
from missing520 import count, fresh


def inspect(t,i):
    z,_ = capture(t,i)
    bits,soft,corr,used = read(t,i)
    first,stock = digits(bits)
    truth = np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    exact = z.d[-1]
    clean = get_clean(t,i)
    w = weights()[0]
    def scores(train,test,d):
        g = w @ train[np.arange(40),:,d]
        vals = (test*(g.conj()*used)[:,:,None]).real.sum(1)
        a,b,c,h = vals.T
        ll = np.column_stack([np.maximum(a,b)-np.maximum(c,h),
                              np.maximum(a,c)-np.maximum(b,h)])
        return ll.ravel()
    np.testing.assert_allclose(scores(corr,corr,first),soft[1],atol=1e-10,rtol=0)
    print(t[2],i,'first/stock errors',(bits!=truth).sum(1).tolist(),flush=True)
    for label,d in [('first',first),('stock',stock),('oracle',exact)]:
        result = []
        for train,test in [(corr,corr),(clean,corr),(corr,clean),(clean,clean)]:
            s = scores(train,test,d)
            q = s.reshape(40,2) @ np.array([[1,1,-1,-1],[1,-1,1,-1]])/2
            cand,_,val = paths(q,1)
            where = count(truth,s)
            best = cand[val.argmax()]
            if label=='first' and train is corr and test is corr:
                assert np.array_equal(best,bits[1])
            result.append((where,int(np.sum(best!=truth))))
        print(label,result,flush=True)


if __name__=='__main__':
    if not (root/'probe').exists():
        build()
    inspect(*fresh[0])
    inspect((5152585,5151157,5153008,2.9,6,7),7)
    inspect(*gain)
