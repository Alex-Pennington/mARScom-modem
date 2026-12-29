"""Paired fractional timing challenge with deterministic held-out inputs."""
import inspect
from pathlib import Path
import sys

import flank753
import mean748
import mixture743 as mix
import noise737
import replay738
from shift656 import replace_once

FRESH = [('clean' if k%2 else 'noise',7540100+k) for k in range(1,5)]
ARMS = ('full','low','early','center','late')


def delayed(signal, delay):
    t = np.arange(-32,33)
    taps = np.sinc(t-delay)*np.kaiser(65,8.6)
    taps /= taps.sum()
    assert abs(t@taps-delay)<.001
    v = np.convolve(np.asarray(signal,dtype=float),taps,mode='same')
    return array.array('h',map(clamp,.8*v))


TRIAL = """
        if rms!=4:
            continue
        raw,rc = decode(xobs)
        if new is None:
            options = [(raw,rc)]
            winner,lag,level = raw,None,None
        else:
            options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
            templates = {}
            for payload,flag in options:
                if payload not in templates:
                    rate,waveform = transmit(payload,False)
                    assert rate==48000 and len(waveform)==len(xobs)
                    templates[payload] = np.asarray(waveform,dtype=float)
            winner,lag,level = rank(np.asarray(xobs,dtype=float),new,templates)
            if cache:
                with open(Path(cache)/f'{a.seed}-{label}-{delay}.npz','xb') as f:
                    np.savez(f, loc=new, observed=xobs, templates=list(templates.values()),
                             correct=[p==a.truth for p in templates],
                             flags=[[f if p==v else -1 for v,f in options] for p in templates])
        flags = [f for v,f in options if v==winner]
        print('test',a.seed,label,delay,int(new is not None),int(raw==a.truth),rc,
              len(set(p for p,f in options)),int(any(p==a.truth for p,f in options)),
              int(winner==a.truth),int(winner is None),sum(flags),len(flags),lag,level,flush=True)
"""


def run(repo,job,timing,fixed,cache=None):
    if cache:
        cache.mkdir()
    base = noise737.old.base
    original, generate = noise737.run, base.run
    mix.FRESH = FRESH

    def subset(repo,job):
        seeds = [s for _,s in FRESH]
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert [s for _,s in base.CASES]==seeds
        generate(repo,job)

    def score(repo,job):
        helper = replace_once(replay738.HELPER,'return errors, int(event',
                              'return payload, int(event')
        funcs = (mean748.conditional,flank753.fit,flank753.rank,delayed)
        source = replace_once(noise737.old.DRIVER,
            "for label in ['full','low','short','30','early','center','late']:",
            """for delay,label in itertools.product((0., .45 if a.seed%4 in (1,2) else -.45), arms):
    if label=='full':
        source = channel(delayed(x,delay),fs)""")
        noise737.old.DRIVER = ('import itertools\n'+helper+''.join(inspect.getsource(f) for f in funcs)
                               +'arms='+repr(ARMS)+'\ncache='+repr(str(cache) if cache else None)+'\n'+source)
        noise737.TRIAL += TRIAL
        original(repo,job)

    base.run = subset
    noise737.run = score
    mix.run(repo,job,timing,fixed)


def check(log):
    pending = {(s,arm,d) for _,s in FRESH for arm in ARMS
               for d in (0.,.45 if s%4 in (1,2) else -.45)}
    groups = {}
    for line in log.read_text().splitlines():
        if not line.startswith('test '):
            continue
        _,s,arm,d,*v = line.split()
        pending.remove((int(s),arm,float(d)))
        flag,stock,sc,n,hit,exact,tie,clean,total = map(int,v[:-2])
        assert {flag,stock,sc,hit,exact,tie}<={0,1} and exact<=hit
        assert 0<=clean<=total<=1+2*flag and (total==0)==bool(tie)
        assert 1<=n<=1+2*flag and not (tie and exact)
        if flag and not tie:
            assert abs(int(v[-2]))<=24 and float(v[-1])>0
        else:
            assert v[-2:]==['None','None']
        key = 'control' if arm in ('full','low') else 'fade',bool(float(d))
        groups.setdefault(key,[]).append([flag,stock,sc,hit,exact,tie,n>1,
            exact and clean==total,exact and clean==0,0<clean<total,
            stock and not exact,not stock and exact,not exact and clean>0])
    assert not pending
    for key,data in groups.items():
        print(*key,len(data),*map(sum,zip(*data)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
