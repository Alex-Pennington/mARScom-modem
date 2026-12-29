"""Keep exact bytes, clean status and list coverage separate under ideal alignment."""
import inspect
from pathlib import Path
import sys

import mean748
import mixture743 as mix
import noise737
import rank750
import replay738
from shift656 import replace_once

FRESH = [('clean' if k % 2 else 'noise',7510100+k) for k in range(1,5)]

SCORE = """
        if a.seed==7440104:
            if label!='late' or rms not in (1,4):
                continue
            group = 'prior'
        elif rms==4 and label in ('early','center','late','full','low'):
            group = 'fade' if center is not None else 'control'
        else:
            continue
        raw, rc = decode(xobs)
        if new is None:
            options = [(raw,rc)]
            winner = raw
        else:
            options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
            winner,_ = rank(xobs,new,[p for p,f in options])
        flags = [f for p,f in options if p==winner]
        assert bool(flags)==(winner is not None)
        print('status',group,*key,int(new is not None),int(raw==a.truth),rc,
              len(set(p for p,f in options)),int(any(p==a.truth for p,f in options)),
              int(winner==a.truth),int(winner is None),sum(flags),len(flags),flush=True)
"""


def run(repo,job,timing,fixed):
    base = noise737.old.base
    original, generate = noise737.run, base.run
    mix.FRESH = [('noise',7440104)]+FRESH

    def subset(repo,job):
        seeds = [s for _,s in mix.FRESH]
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert [s for _,s in base.CASES]==seeds
        generate(repo,job)

    def score(repo,job):
        helper = replace_once(replay738.HELPER,'return errors, int(event',
                              'return payload, int(event')
        noise737.old.DRIVER = (helper+inspect.getsource(mean748.conditional)
                               +inspect.getsource(rank750.rank)+noise737.old.DRIVER)
        noise737.TRIAL += SCORE
        original(repo,job)

    base.run = subset
    noise737.run = score
    mix.run(repo,job,timing,fixed)


def check(log):
    pending = {('prior',7440104,'late',q) for q in (1,4)}
    pending.update(('control' if arm in ('full','low') else 'fade',s,arm,4)
                   for _,s in FRESH for arm in ('full','low','early','center','late'))
    groups = {}
    for line in log.read_text().splitlines():
        if not line.startswith('status '):
            continue
        _,group,seed,arm,q,*values = line.split()
        pending.remove((group,int(seed),arm,int(q)))
        flag,stock,sc,n,hit,exact,tie,clean,total = map(int,values)
        assert {flag,stock,sc,hit,exact,tie}<={0,1} and exact<=hit
        assert 0<=clean<=total<=1+2*flag and (total==0)==bool(tie)
        assert 1<=n<=1+2*flag and not (tie and exact)
        groups.setdefault(group,[]).append([flag,stock,sc,hit,exact,tie,n>1,
            exact and clean==total,exact and clean==0,0<clean<total,
            stock and not exact,not stock and exact,not exact and clean>0])
    assert not pending
    for key,data in groups.items():
        print(key,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
