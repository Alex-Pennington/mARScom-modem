# SPDX-License-Identifier: GPL-3.0-or-later
"""For the 20 successful clean interventions, measure admission versus
actual noisy ranking in the augmented list. Clean inputs generate paths
only. The optional focus set is from the complete triple521 enumeration."""
from itertools import combinations
import numpy as np
from pairs521 import projection, get_clean, maxlog, swaps, fresh, capture, read, payloads
from soft521 import extend, inputs, score_truth, binary


def distances(v,exact,scores):
    labels = v.d[:-1].astype(int)
    signs = 1-2*binary(labels).astype(int)
    bit = signs @ maxlog(scores).ravel()
    joint = scores[np.arange(40),labels].sum(1)
    truth = np.flatnonzero((labels==exact).all(1)).item()
    def summarize(score):
        best = score.argmax()
        return [int((score>score[truth]+1e-10).sum())+1,
                int((signs[best]!=signs[truth]).sum()),
                int((payloads(labels[[best,truth]])[0]!=payloads(labels[[best,truth]])[1]).sum())]
    return [summarize(s) for s in (bit,joint)]


def inspect(t,i):
    native = read(t,i)
    scores,project = projection(native)
    observed = maxlog(scores)
    clean = maxlog(project(get_clean(t,i)))
    z,adj = capture(t,i)
    v = inputs(z)
    exact = z.d[-1]
    truth = np.roll(payloads(exact[None])[0].astype(int),-6)
    focus = [6,11,15,23,26,27,28,29,33]
    groups = np.array([(j,k,38) for j,k in combinations(focus,2)])
    ranks = swaps(truth,observed,clean,groups)
    assert (ranks<=24).sum()==20
    for cols,r in zip(groups,ranks):
        if r>24:
            continue
        ll = observed.copy()
        ll[cols] = clean[cols]
        x = extend(v,ll)
        placed,coded,errors = score_truth(x,adj,native,exact)
        assert len(placed)==3
        print(*cols,int(r),x.N-v.N,*placed,*coded,*errors,
              *sum(distances(x,exact,scores),[]),flush=True)


if __name__=='__main__':
    inspect(*fresh[0])
