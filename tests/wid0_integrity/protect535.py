# SPDX-License-Identifier: GPL-3.0-or-later
"""Stress the correct neighbor control without allowing changes to its output.
Keep the measured samples even when the stock echo detector returns zero.
"""
from delay531 import profile
from pair535 import (ROOT, map529, project, shape, word, unpack, np, block,
                     read, BANDS, estimate)
from rank535 import quadratic, EPS
from mix535 import lead


def inspect():
    s = 5351501
    profile(s)
    r = read(s)
    assert not r.delay
    fits = estimate(r)
    choices = sorted(set(item[:2] for item in fits))
    print(s,choices,'positive',sum(t[3]>0 for t in fits[:4]),flush=True)
    for i in (7,8):
        z = map529.grid(s,'stock',i)
        meta,passes = block(s,i)
        assert passes[0]!=passes[1]==passes[2]
        pools = [np.array(passes)]
        models = []
        for b,d in choices:
            m = shape(z,BANDS[b],r.frequency,d)
            models.append(m)
            for g in (shape(z,None,0,d),m):
                pools.extend(project(g,j)[0] for j in range(3))
        words = np.unique(np.concatenate(pools))
        scores = [quadratic(m,words) for m in models]
        ref = unpack((ROOT/str(s)/'reference').read_text())
        truth = word(ref[i*40:i*40+40])
        assert passes[2]==truth
        print(i,'pass errors',[int(w^truth).bit_count() for w in passes],len(words),flush=True)
        for choice,v in zip(choices,scores):
            ranks = 1+(v>v[words==truth]+EPS).sum(0)
            pick,gap,ok = lead(words,v)
            print(choice,ranks,'winner errors',[int(w^truth).bit_count() for w in words[v.argmax(0)]],
                  'unanimous',ok,'min center margin',round(gap*1000,4),flush=True)


if __name__=='__main__':
    inspect()
