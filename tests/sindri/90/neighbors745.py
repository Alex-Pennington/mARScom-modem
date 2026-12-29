"""Diagnose agreement across the three adjacent timing hypotheses, offline only."""
from collections import Counter
import inspect
from pathlib import Path
import sys

import fit740
import gap744
import mixture743 as mix
import noise737
import replay738

REPLAY = """
        if key not in chosen:
            continue
        group,c,a0,b0 = chosen[key]
        assert (center,after,new) == (c,a0,b0)
        raw, stockclean = decode(xobs)
        candidates = [decode(fitted(xobs, new+k)) for k in (-1,0,1)]
        errors, flags = zip(*candidates)
        common = set.intersection(*errors)
        majority = set.union(*(p&q for p,q in zip(errors,errors[1:]+errors[:1])))
        assert abs(new-center)<=1
        print('neighbor',group,*key,new-center,len(raw),stockclean,
              *(len(e) for e in errors),*flags,
              len({frozenset(e) for e in errors}),len(common),len(majority),
              len(errors[1]-raw),len(majority-raw),flush=True)
"""


def selected(timing, saved, fresh):
    orig = mix.prior.FRESH
    try:
        gap744.check(timing, saved, fresh)
    finally:
        mix.prior.FRESH = orig
    keys = {}
    for log in (saved, fresh):
        for line in log.read_text().splitlines():
            if not line.startswith('fit '):
                continue
            _,s,arm,rms,c,a,b,_ = line.split()
            if (s,arm)==('7440101','late'):
                assert c==a==b
                group = 'control'
            elif c!=b:
                group = 'lost' if c==a else 'shared'
            else:
                continue
            keys[int(s),arm,int(rms)] = group,int(c),int(a),int(b)
    assert Counter(r[0] for r in keys.values()) == dict(control=3, lost=4, shared=8)
    return keys


def run(repo, job, timing, fixed, saved, fresh):
    keys = selected(timing, saved, fresh)
    kernel, _ = fit740.design()
    original = noise737.run
    base = noise737.old.base
    generate = base.run

    def subset(repo, job):
        seeds = {s for s,_,_ in keys}
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert sorted(s for _,s in base.CASES) == sorted(seeds)
        generate(repo, job)

    def replay(repo, job):
        noise737.TRIAL += REPLAY
        noise737.old.DRIVER = (replay738.HELPER+inspect.getsource(fit740.fitted)
                               +'weights='+repr(kernel.tolist())+'\nchosen='+repr(keys)+'\n'
                               +noise737.old.DRIVER)
        original(repo, job)

    base.run = subset
    noise737.run = replay
    mix.FRESH = mix.FRESH+gap744.FRESH
    mix.run(repo, job, timing, fixed)


def check(timing, saved, fresh, log):
    keys = selected(timing, saved, fresh)
    groups = {}
    for line in log.read_text().splitlines():
        if not line.startswith('neighbor '):
            continue
        _,label,seed,arm,q,*v = line.split()
        kind,c,_,b = keys.pop((int(seed),arm,int(q)))
        delta,raw,clean,l,m,r,cl,cm,cr,count,common,vote,new,added = map(int,v)
        assert kind==label and b-c==delta and {clean,cl,cm,cr}<={0,1}
        assert 0<=common<=min(l,m,r) and common<=vote and 1<=count<=3
        assert 0<=new<=m and 0<=added<=vote
        bad = (l,m,r)
        assert count>=len(set(bad))
        groups.setdefault(kind,[]).append([raw==0,m==0,cm and m>0,min(bad)==0,
            bad[1-delta]==0,count==1,count==1 and m>0,common>0,vote==0,
            m==0 and vote>0,m>0 and vote==0,new,added])
    assert not keys
    for kind, data in groups.items():
        print('totals',kind,len(data),*map(sum,zip(*data)))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
