# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic only. Test the 'new word' restriction on the exposure set.
Never infer an EOM from truth. Report unsafe counterfactuals separately.
"""
from archive534 import ARCHIVE
from mix535 import (np, ROOT, json, read, CASES, entry, block, probe, word, unpack,
                    outcome, freeze, translate, score, combine, lead)
from rank535 import quadratic


def survey():
    for s in sorted(set(ARCHIVE+CASES+(5350502,5350503,5350504))):
        path = ROOT/str(s)
        t,_,_,_,[stock] = json.loads((path/'receiver').read_text())
        i = stock[4]
        if stock[2] or i<1 or not (path/f'stock.{i}').exists():
            continue
        spec = entry(s,stock)
        if isinstance(spec,str):
            continue
        r,band,pair,ds = spec
        _,base = block(s,i)
        ref = (path/'reference').read_text()
        if 4*len(ref)<40*(i+1):
            print(s,'partial',flush=True)
            continue
        truth = word(unpack(ref)[i*40:i*40+40])
        print('eligible',s,i,ds,'pass errors',[int(w^truth).bit_count() for w in base],flush=True)
        # Prior combined-score logs already exclude a matching original
        # pass for the archived repairs. Only recompute untested comparisons.
        if s in (5341205,5330305,5334201,5330304,5310204,5350502):
            continue
        z,words = freeze(s,i,r,band,pair)
        for d in ds:
            m = translate(z,band,r.frequency,d)
            v = quadratic(m,words)
            pick,_,ok = lead(words,v)
            if pick not in base or not ok:
                print(s,d,'not a common pass',flush=True)
                break
            if d==ds[0]:
                result = pick
            if result!=pick:
                print(s,'split',flush=True)
                break
            full = score(m,words)
            w,gap,ok = lead(words,combine(full))
            print(s,d,'match',base.index(pick),'min gap',round(1000*gap,6),ok,flush=True)
            if w!=pick or not ok:
                break
        else:
            out,why = probe(s,stock,{i:result})
            print('post hoc',s,why,out[3],outcome(out,ref,t[8]),flush=True)


if __name__=='__main__':
    survey()
