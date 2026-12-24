# SPDX-License-Identifier: GPL-3.0-or-later
"""Find minimal triples on the missed case, then group successes by span."""
from pairs521 import (np, combinations, fresh, swaps, capture, read, payloads,
                      projection, maxlog, get_clean, count)


def inspect(t,i):
    z,_ = capture(t,i)
    truth = np.roll(payloads(z.d[[-1]])[0].astype(int),-6)
    scores,project = projection(read(t,i))
    observed = maxlog(scores)
    clean = maxlog(project(get_clean(t,i)))
    triples = np.array(list(combinations(range(40),3)))
    for name,swap in [('clean',clean),('erase',np.zeros_like(clean))]:
        ranks = swaps(truth,observed,swap,triples)
        kept = triples[ranks<=24]
        span = kept[:,2]-kept[:,0]
        print(name,len(kept),len(triples),'span <=4,5-12,13+',
              np.histogram(span,[1,5,13,40])[0].tolist(),flush=True)
        if len(kept):
            print('counts',np.bincount(kept.ravel(),minlength=40).tolist())
            for j in np.argsort(ranks,kind='stable')[:min(10,len(kept))]:
                ll = observed.copy()
                ll[triples[j]] = swap[triples[j]]
                assert ranks[j]==count(truth,ll.ravel())
                print(triples[j].tolist(),ranks[j],flush=True)


if __name__=='__main__':
    inspect(*fresh[0])
