# SPDX-License-Identifier: GPL-3.0-or-later
"""Four-by-four list exchange on existing draws within each fixed lock.
Use an independent noise draw for the proposal bank only. Same full
waveform, lock, history and score rows for all donors in each comparison.
Diagnostic only. No deployment access to donor inputs is assumed.
"""
from search548 import (np, prepare, pairs, process_time, inputs, wins, sample,
                       generate, replay, archive, reference, digits)


def exchange(p,first):
    h = archive(p)
    _,_,sd,g,f,t = replay(p)
    draws = list(range(first,first+4))
    candidates = [inputs(p,h,g[0]+sd*sample(wave,f,t)) for wave in generate(draws)[1]]
    for n,(words,q,held,pools) in zip(draws,candidates):
        d = digits((words[:,None]>>np.arange(40))&1)
        pick = int(words[q[np.arange(40),d].sum(1).argmax()])
        beaten = []
        for donor,_,_,_ in candidates:
            assert pick in donor
            row,leaders = wins(held,donor,pick)
            beaten.append(int(6-row[0]))
        _,leaders = wins(held,words,pick)
        rivals = sorted(set(leaders[:,0].ravel())-{pick})
        truth = reference(p.seed,p.block)
        print(n,'nomination errors',(truth^pick).bit_count(),
              'failures per donor',beaten,'rivals',len(rivals),flush=True)
        for r in rivals:
            support = [any(r in x for x in pools[i::2]) for i in (0,1)]
            coded = digits((np.array([r,pick])[:,None]>>np.arange(40))&1)
            val = held[:,0][...,np.arange(40),coded].sum(-1)
            print('errors',int(r^truth).bit_count(),'original support',support,
                  'in banks',[int(r in c[0]) for c in candidates],
                  'digit differences',int((coded[0]!=coded[1]).sum()),
                  'nomination lead by timing and train side',
                  (val[...,1]-val[...,0]).round(2).tolist(),flush=True)


if __name__=='__main__':
    prepare()
    for p in pairs():
        if p.seed in (5350501,5411503):
            start = process_time()
            exchange(p,5481001 if p.seed==5350501 else 5481005)
            print('CPU',round(process_time()-start,3),flush=True)
