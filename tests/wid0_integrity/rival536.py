# SPDX-License-Identifier: GPL-3.0-or-later
"""Can held-out fits conditioned on each word detect a stable false winner?"""
from refit536 import (np, context, estimate, translate, union, held, fixed, refits,
                      ROOT, fit, word, unpack, quadratic, EPS)


def test(s,i):
    r,band,pair,_,base,_,z,_ = context(s,i)
    d = estimate(r)[-1][2]
    words = union(z,base,band,r.frequency,pair)
    z = translate(z,band,r.frequency,d)
    shared = fixed(z,words,held(z,4))
    q = quadratic(z,words)
    different = refits(z,words,4)
    candidates = np.array([words[v[:,1].argmax()] for v in (shared,q,different)])
    if candidates[0]!=candidates[1]:
        for j in (0,1):
            values = fixed(z,candidates[:2],fit(z,candidates[j],4))
            print(s,'training word index',j,'quadratic over shared',
                  np.round(1000*(values[1]-values[0]),3),flush=True)
    truth = word(unpack((ROOT/str(s)/'reference').read_text())[40*i:40*i+40])
    print(s,i,len(words),d,'center winner errors',[int(w^truth).bit_count() for w in candidates],
          'center in original passes',[bool(w in base) for w in candidates],flush=True)
    for name,v in zip(('shared','quadratic','refit'),(shared,q,different)):
        a = v[words==truth][0]
        print(name,'winner errors',[int(w^truth).bit_count() for w in words[v.argmax(0)]],
              'ranks',1+(v>a+EPS).sum(0),'margin',np.round(1000*(a-v[words!=truth].max(0)),3),
              flush=True)


if __name__=='__main__':
    for case in [(5310204,3),(5350503,5),(5302203,2)]:
        test(*case)
