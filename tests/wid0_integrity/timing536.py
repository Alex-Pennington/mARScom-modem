# SPDX-License-Identifier: GPL-3.0-or-later
"""Ablate sample phase in the scoring templates only, behind all vetoes."""
from copy import copy
from refit536 import (np, read, estimate, context, BANDS, block, grid, ROOT,
                     union, translate, held, fixed, refits, word, unpack, EPS)


def test(s,i):
    r = read(s)
    b,_,d,_,_ = estimate(r)[-1]
    if s in (5360502,5360503):
        band,pair,base,z = BANDS[b],(-11,-10),block(s,i)[1],grid(s,i,ROOT,'stock')
    else:
        _,band,pair,_,base,_,z,_ = context(s,i)
    words = union(z,base,band,r.frequency,pair)
    # sample(n,tau) adds tau at 9600 Hz. Grid advances two samples.
    # Retain the same test and guard indices, y and gain polynomial basis.
    scores = []
    for shift in (-1,0,1):
        phase = copy(z)
        phase.start += shift/2
        m = translate(phase,band,r.frequency,d)
        m.start = z.start
        assert m.y is z.y
        v = fixed(m,words,held(m,4))
        scores.append(v)
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*(i+1)])
    print(s,i,d,len(words),'shared gain rows = early,center,late templates',flush=True)
    for v in scores:
        report(v,words,truth)
    if s in (5360502,5360503,5350502):
        # Full-list, candidate-specific guarded refit. Score late samples
        # with the late bank, retaining the other columns as controls.
        print('candidate gains late template',flush=True)
        report(refits(m,words,4),words,truth)


def report(v,words,truth):
    a = v[words==truth][0]
    print('errors',[int(w^truth).bit_count() for w in words[v.argmax(0)]],
          'ranks',1+(v>a+EPS).sum(0),'margins',np.round(1000*(a-v[words!=truth].max(0)),3),
          'peak',np.round(1000*v.max(0),3),flush=True)


if __name__=='__main__':
    for case in [(5360502,9),(5360503,2),(5350502,5),(5350503,5),(5302203,2),
                 (5350501,4),(5350501,5)]:
        test(*case)
