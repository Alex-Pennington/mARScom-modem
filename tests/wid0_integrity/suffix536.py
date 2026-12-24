# SPDX-License-Identifier: GPL-3.0-or-later
"""Does the subsequent damaged block also show conflicting fit winners?
Only the original stop is replayed, never change the following word.
"""
from pathlib import Path
from refit536 import (np, context, estimate, translate, union, held, fixed, refits,
                      ROOT, grid, word, unpack, quadratic, probe, outcome, json)
from transfer536 import passes


def run():
    s = 5310204
    p = ROOT/str(s)
    stock = json.loads((p/'receiver').read_text())[4][0]
    r,band,pair,_,base,_,z,_ = context(s,3)
    d = estimate(r)[-1][2]
    words = union(z,base,band,r.frequency,pair)
    v = quadratic(translate(z,band,r.frequency,d),words)
    pick = int(words[v[:,1].argmax()])
    out,why = probe(s,stock,{3:pick})
    assert out[2] and out[3]>=200 and why!='clean'
    folder = Path('mix535/3')
    base = passes(s,4,folder,'resume')
    z = grid(s,4,folder,'resume')
    words = union(z,base,band,r.frequency,pair)
    m = translate(z,band,r.frequency,d)
    scores = [fixed(m,words,held(m,4)),quadratic(m,words),refits(m,words,4)]
    ref = (p/'reference').read_text()
    label,errors = outcome(out,ref,'dual')
    print('endpoint',label,out[3],why,[(i,n) for i,n in enumerate(errors) if n],flush=True)
    truth = word(unpack(ref)[160:200])
    print('block 4',len(words),'pass errors',[int(w^truth).bit_count() for w in base],
          'nearest',min(int(w^truth).bit_count() for w in words),
          'center winners',len(set(int(words[v[:,1].argmax()]) for v in scores)),flush=True)
    for name,v in zip(('shared','quadratic','refit'),scores):
        best = words[v.argmax(0)]
        print(name,'winner errors',[int(w^truth).bit_count() for w in best],
              'lead',np.round(1000*np.diff(np.sort(v,axis=0)[-2:],axis=0)[0],3),
              'in passes',[bool(w in base) for w in best],flush=True)


if __name__=='__main__':
    run()
