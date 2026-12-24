# SPDX-License-Identifier: GPL-3.0-or-later
"""Explain the two reused-fade repairs, fresh abstentions and missing stop.
Diagnostic only. Never apply changes to an exact control.
"""
from compact539 import (np, json, ROOT, grid, patch, project532, paths, fit,
                        matrix, held, fixed, refits, block, unpack)
from freeze539 import read, estimate, BANDS
from rank535 import translate, quadratic
from map529 import word


def inspect(s,i):
    p = ROOT/str(s)
    z = grid(s,i,ROOT,'stock')
    meta,base = block(s,i)
    assert z.lag
    r = read(s)
    band,_,d,_,_ = estimate(r)[-1]
    models = [('native',z),('preamble',translate(z,BANDS[band],r.frequency,d))]
    print(s,i,'lag',z.lag,'prior',d,'quality',round(float(meta[5]),6),'alt',meta[6],flush=True)
    for label,m in models:
        with patch.object(project532,'paths',lambda q,n:paths(q,2)):
            results = [project532.project(m,j) for j in range(3)]
        leaders = np.array([a[2] for a in results])
        words = np.unique(np.concatenate([a[0] for a in results]+[np.array(base)]))
        scores = np.column_stack([fixed(m,words,held(m,4))[:,1],quadratic(m,words)[:,1],
                                  refits(m,words,4)[:,1]])
        winner = words[scores.argmax(0)]
        truth = word(unpack((p/'reference').read_text())[40*i:40*i+40])
        def err(ws):
            return [int(w^truth).bit_count() for w in ws]
        def quality(w):
            return fit(z,matrix(z,w)).max()
        delta = 1000*(quality(leaders[1])-quality(base[2]))
        print(label,'base errors',err(base),'projected errors',err(leaders),
              'admitted',[int(truth in row[0]) for row in results],
              'union winners',err(winner),'native delta per thousand',round(delta,4),
              'center distance to final',int(leaders[1]^base[2]).bit_count(),flush=True)
        if truth in words:
            gap = scores[words==truth][0]-scores[words!=truth].max(0)
            print('truth lead per thousand',np.round(1000*gap,4),flush=True)


if __name__=='__main__':
    for case in [(5390504,2),(5390504,3),(5390505,4),(5390506,4),(5390502,3)]:
        inspect(*case)
