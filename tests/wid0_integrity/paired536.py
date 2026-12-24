# SPDX-License-Identifier: GPL-3.0-or-later
"""Post-hoc full-list scoring of each disputed word on the same burst.
No parser release. Preserve earlier disagreements and zero-lag vetoes.
"""
from delay531 import profile
from confirm536 import held, fixed
from transfer536 import (np, ROOT, grid, union, translate, read, estimate, BANDS,
                         block, word, unpack, EPS)
from rank535 import quadratic


def audit(seed,indices,pair):
    r = read(seed)
    fits = estimate(r)
    band,d,sub,_,_ = fits[-1]
    assert band and d in pair
    print(seed,'preamble',[(b,k,t,round(float(g),3)) for b,k,t,g,_ in fits[:4]],flush=True)
    for i in indices:
        base = block(seed,i)[1]
        z = grid(seed,i,ROOT,'stock')
        words = union(z,base,BANDS[band],r.frequency,pair)
        all_scores = []
        for lag in sorted(set(pair)|{sub}):
            m = translate(z,BANDS[band],r.frequency,lag)
            v = np.hstack((quadratic(m,words),fixed(m,words,held(m,1)),fixed(m,words,held(m,4))))
            all_scores.append(v)
        truth = word(unpack((ROOT/str(seed)/'reference').read_text())[40*i:40*i+40])
        print('block',i,len(words),'pass errors',[int(w^truth).bit_count() for w in base],
              'nearest',min(int(w^truth).bit_count() for w in words),flush=True)
        for lag,v in zip(sorted(set(pair)|{sub}),all_scores):
            best = words[v.argmax(0)]
            gap = (v[words==truth][0]-v[words!=truth].max(0)).min() if truth in words else None
            ranks = 1+(v>v[words==truth]+EPS).sum(0) if truth in words else None
            print(i,lag,'errors',[int(w^truth).bit_count() for w in best],
                  'truth ranks',ranks,'min gap',None if gap is None else round(1000*gap,4),flush=True)


if __name__=='__main__':
    profile(5360502)
    audit(5360502,(1,9),(-11,-10))
    audit(5360503,(0,2,4),(-11,-10))
    audit(5350501,(4,5),(-10,-9))
