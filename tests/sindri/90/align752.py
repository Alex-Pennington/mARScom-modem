"""Hold receiver events fixed. Change the alignment of the regenerated template."""
import inspect
from pathlib import Path
import sys

import flags751
import mean748
import mixture743 as mix
import noise737
import rank750
import replay738
from shift656 import replace_once

KEYS = {k for k,v in rank750.KEYS.items() if v!='control'}
KEYS.update({(7510102,'center',4), (7510103,'late',4),
             (7510104,'early',4), (7510104,'center',4)})
OFFSETS = (0,-1,1,-20,20)

TRIAL = """
        if key not in panel:
            continue
        options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
        payloads = [v for v,f in options]
        assert len(set(payloads))>1
        for dt in offsets:
            winner,gap = rank(xobs,new,payloads,dt)
            flags = [f for v,f in options if v==winner]
            if not dt:
                assert winner==a.truth and all(flags)==(a.seed!=7440104)
            print('align',*key,dt,int(winner==a.truth),int(winner is None),
                  sum(flags),len(flags),flush=True)
"""


def run(repo,job,timing,fixed):
    base = noise737.old.base
    original, generate = noise737.run, base.run
    mix.FRESH = [('noise',7440104)]+flags751.FRESH

    def subset(repo,job):
        seeds = {s for s,_,_ in KEYS}
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert sorted(s for _,s in base.CASES)==sorted(seeds)
        generate(repo,job)

    def score(repo,job):
        helper = replace_once(replay738.HELPER,'return errors, int(event',
                              'return payload, int(event')
        rank = replace_once(inspect.getsource(rank750.rank),'loc, candidates):',
                            'loc, candidates, dt):')
        rank = replace_once(rank,'rendered,dtype=float)[loc+t]',
                            'rendered,dtype=float)[loc+t-dt]')
        noise737.old.DRIVER = (helper+inspect.getsource(mean748.conditional)+rank
                               +'panel='+repr(sorted(KEYS))+'\noffsets='+repr(OFFSETS)+'\n'
                               +noise737.old.DRIVER)
        noise737.TRIAL += TRIAL
        original(repo,job)

    base.run = subset
    noise737.run = score
    mix.run(repo,job,timing,fixed)


def check(log):
    pending = {(k,dt) for k in KEYS for dt in OFFSETS}
    groups = {dt:[] for dt in OFFSETS}
    for line in log.read_text().splitlines():
        if not line.startswith('align '):
            continue
        _,s,arm,q,d,w,t,c,n = line.split()
        dt,exact,tie,clean,total = map(int,(d,w,t,c,n))
        pending.remove(((int(s),arm,int(q)),dt))
        assert 0<=clean<=total<=3 and (total==0)==bool(tie)
        assert exact in (0,1) and tie in (0,1) and exact+tie<=1
        groups[dt].append([exact,tie,exact and clean==total,
                           not exact and clean>0,not exact and s.startswith('751')])
    assert not pending
    for dt,rows in groups.items():
        print(dt,len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
