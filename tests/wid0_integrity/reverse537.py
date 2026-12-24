# SPDX-License-Identifier: GPL-3.0-or-later
"""After the frozen check, audit a disputed predecessor before a weak stop.
Keep this outside guard537. Record eligibility separately from oracle errors.
"""
from pathlib import Path
import json
import numpy as np
from phase537 import PhaseBoundary, WORK, freeze, root, grid, passes, read, BANDS, union
from drift537 import measure, warped
from guard537 import check, fixed, held, quadratic, refits
from refit536 import word, unpack
from mix535 import probe, outcome


def audit(seed,pair):
    path = root/str(seed)
    t,_,_,_,[stock] = json.loads((path/'receiver').read_text())
    stop = stock[4]
    assert not stock[2]
    case = (seed,stop-2,(stop-1,stop),None)
    try:
        phase = freeze(case)
    except PhaseBoundary as exc:
        print('phase boundary',exc,flush=True)
        return
    fits = measure(case,phase)
    if not fits:
        return
    print(seed,'clock accepted',all(m['improvement']>0 for m in fits),flush=True)
    r = read(seed)
    band,d = BANDS[phase['band']],phase['delay']
    picks = {}
    for i in case[2]:
        z = grid(seed,i,root,'stock')
        base = passes(seed,i,root,'stock')
        words = union(z,base,band,r.frequency,pair)
        scored = []
        for side,f in enumerate(fits):
            file = WORK/f'reverse_{seed}_{i}_{side}.npz'
            offset = f['offsets'][str(i)]
            m = warped(z,band,r.frequency,d,f['ratio'],offset)
            if file.exists():
                data = np.load(file)
                np.testing.assert_array_equal(data['words'],words)
                assert data['ratio']==f['ratio'] and data['offset']==offset
                v = data['scores']
            else:
                v = np.column_stack([fixed(m,words,held(m,4))[:,1],
                                     quadratic(m,words)[:,1],refits(m,words,4)[:,1]])
                tmp = file.with_suffix('.tmp.npz')
                np.savez(tmp,words=words,scores=v,ratio=f['ratio'],offset=offset)
                tmp.replace(file)
            scored.append((v,check(m,words,v)))
        chosen = [w for _,w in scored]
        if chosen[0] is not None and chosen[0]==chosen[1]:
            picks[i] = chosen[0]
        ref = (path/'reference').read_text()
        truth = word(unpack(ref)[40*i:40*(i+1)])
        print(seed,i,'words',len(words),'pass errors',[int(w^truth).bit_count() for w in base],
              'nearest',min(int(w^truth).bit_count() for w in words),'rank accepted',i in picks,flush=True)
        for v,_ in scored:
            print('winner errors',[int(w^truth).bit_count() for w in words[v.argmax(0)]],
                  'lead',np.round(1000*np.diff(np.sort(v,axis=0)[-2:],axis=0)[0],3),flush=True)
    if stop in picks:
        for count in (1,2):
            if count==2 and (stop-1 not in picks or picks[stop-1]==passes(seed,stop-1,root,'stock')[2]):
                break
            edits = {i:picks[i] for i in range(stop-count+1,stop+1)}
            out,why = probe(seed,stock,edits)
            label,errors = outcome(out,ref,t[8])
            print(seed,count,'edited',label,out[3],why,[(j,n) for j,n in enumerate(errors) if n],flush=True)


if __name__=='__main__':
    audit(5370503,(-11,-10))
    # Negative control with inconsistent preamble spacing, never eligible.
    audit(5370504,(10,11))
