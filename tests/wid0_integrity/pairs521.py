# SPDX-License-Identifier: GPL-3.0-or-later
"""Paired evaluation swaps with fixed tracking, first-pass labels and gain.
Reference and clean observations are restricted to attribution."""
from itertools import combinations
import numpy as np
from bins520 import within, maxlog, digits, read, weights, capture, payloads
from bins520 import fresh, gain, get_clean, count
from list514 import paths

regression = ((5152585,5151157,5153008,2.9,6,7),7)
targets = [fresh[0],regression,gain]


def projection(native):
    bits,soft,corr,used = native
    first = digits(bits)[0]
    fitted = weights()[0] @ corr[np.arange(40),:,first]
    def project(obs):
        return (obs*(fitted.conj()*used)[:,:,None]).real.sum(1)
    scores = project(corr)
    np.testing.assert_allclose(maxlog(scores).ravel(),soft[1],atol=1e-10,rtol=0)
    return scores,project


def generated(ll,width=24):
    q = ll @ np.array([[1,1,-1,-1],[1,-1,1,-1]])/2
    return paths(q,width)


def swaps(truth,observed,replacement,pairs):
    out = []
    for start in range(0,len(pairs),32):
        group = pairs[start:start+32]
        ll = np.broadcast_to(observed,(len(group),40,2)).copy()
        ll[np.arange(len(group))[:,None],group] = replacement[group]
        out.extend(within(truth,ll.reshape(-1,80)))
    return np.array(out)


def inspect(t,i):
    z,_ = capture(t,i)
    truth = np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    scores,project = projection(read(t,i))
    observed = maxlog(scores)
    clean = maxlog(project(get_clean(t,i)))
    pairs = np.array(list(combinations(range(40),2)))
    base = count(truth,observed.ravel())
    print(t[2],i,'original rank',base,flush=True)
    for label,replacement in [('clean',clean),('erase',np.zeros_like(clean))]:
        ranks = swaps(truth,observed,replacement,pairs)
        kept = pairs[ranks<=24]
        sep = kept[:,1]-kept[:,0]
        print(label,'kept',len(kept),'first',int((ranks==1).sum()),
              'range',ranks.min(),ranks.max(),'sep 1-4/5-12/13+',
              np.histogram(sep,[1,5,13,40])[0].tolist(),flush=True)
        if len(kept)<=40:
            print('effective',kept.tolist(),ranks[ranks<=24].tolist(),flush=True)
        elif len(kept)>=740:
            print('lost',pairs[ranks>24].tolist(),flush=True)
        # Independently enumerate the true rank on the boundary cases.
        for k in sorted(set([int(ranks.argmin()),int(ranks.argmax()),
                             int(np.argmin(abs(ranks-24)))])):
            ll = observed.copy()
            ll[pairs[k]] = replacement[pairs[k]]
            actual = count(truth,ll.ravel())
            assert min(actual,25)==ranks[k]
            print('check',pairs[k].tolist(),actual,flush=True)


if __name__=='__main__':
    for key,block in targets:
        inspect(key,block)
