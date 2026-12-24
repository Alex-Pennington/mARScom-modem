# SPDX-License-Identifier: GPL-3.0-or-later
"""Exposed bypass only. Do not reopen the frozen check or release a result."""
from compact539 import (np, json, grid, ROOT, patch, project532, paths, block,
                        refits, held, fixed, outcome, unpack)
from rank535 import translate, quadratic
from mix535 import probe, read, estimate, BANDS, word


def inspect():
    s = 5390502
    p = ROOT/str(s)
    t,_,_,_,[stock] = json.loads((p/'receiver').read_text())
    i = stock[4]
    assert not stock[2] and i==3
    z = grid(s,i,ROOT,'stock')
    r = read(s)
    band,_,d,_,_ = estimate(r)[-1]
    m = translate(z,BANDS[band],r.frequency,d)
    base = block(s,i)[1]
    with patch.object(project532,'paths',lambda q,n:paths(q,2)):
        rows = [project532.project(m,j) for j in range(3)]
    words = np.unique(np.concatenate([row[0] for row in rows]+[np.array(base)]))
    scores = np.column_stack([fixed(m,words,held(m,4))[:,1],quadratic(m,words)[:,1],
                              refits(m,words,4)[:,1]])
    picks = words[scores.argmax(0)]
    assert len(set(picks))==1 and picks[0]==rows[1][2]
    out,why = probe(s,stock,{i:int(picks[0])})
    ref = (p/'reference').read_text()
    truth = word(unpack(ref)[40*i:40*i+40])
    print('selected errors',int(truth^picks[0]).bit_count(),'label',outcome(out,ref,t[8]),
          'endpoint',out[3],'blocks',out[4],'veto',why,flush=True)
    print('earlier differences',[j for j in range(i) if len(set(block(s,j)[1]))>1])
    for width in (1,2,4,8,24):
        with patch.object(project532,'paths',lambda q,n:paths(q,width)):
            w,a,b = project532.project(m,2)
        print('late width',width,'truth start rank',(np.flatnonzero(w==truth)%width+1).tolist(),
              'errors',int(a^truth).bit_count(),int(b^truth).bit_count(),flush=True)


if __name__=='__main__':
    inspect()
