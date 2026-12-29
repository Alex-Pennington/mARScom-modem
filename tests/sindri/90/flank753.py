"""Fit lag and positive level on two flanks, then score the center separately."""
import inspect
from pathlib import Path
import sys

import align752 as previous
import mean748
import mixture743 as mix
import noise737
import replay738
from shift656 import replace_once


def fit(obs, loc, template):
    flank = loc+np.r_[-2160:-1201,1202:2161]
    target = obs[flank]
    offsets = np.arange(-24,25)
    design = template[flank[None,:]+offsets[:,None]]
    energy = np.sum(design**2,axis=1)
    assert np.all(energy>0)
    levels = (design@target)/energy
    losses = np.sum((design*levels[:,None]-target)**2,axis=1)
    losses[levels<=0] = np.inf
    best, second = np.argsort(losses)[:2]
    if not losses[best]<losses[second]:
        return None
    return int(offsets[best]),float(levels[best])


def rank(obs, loc, templates):
    t = np.arange(-1201,1202)
    measured = obs[loc+t]
    scores = []
    for payload, template in templates.items():
        result = fit(obs,loc,template)
        if result is None:
            return None,None,None
        lag, level = result
        segment = level*template[loc+t+lag]
        costs = []
        for shift in (-1,0,1):
            g = np.sin(np.pi*np.minimum(abs(t-shift),1200)/2400)
            costs.append(float(np.sum((measured-g*segment)**2/((900*g)**2+4**2+1/12))))
        scores.append((min(costs),payload,lag,level))
    scores.sort()
    if len(scores)>1 and scores[0][0]==scores[1][0]:
        return None,None,None
    return scores[0][1:]


def shifted(x, dt):
    y = np.roll(x,dt)
    if dt>0:
        y[:dt] = 0
    elif dt<0:
        y[dt:] = 0
    return y


TRIAL = """
        if key not in panel:
            continue
        options = [decode(conditional(xobs,new+k,banks)) for k in (-1,0,1)]
        templates = {}
        for payload,flag in options:
            if payload not in templates:
                rate,waveform = transmit(payload,False)
                assert rate==48000 and len(waveform)==len(xobs)
                templates[payload] = np.asarray(waveform,dtype=float)
        assert len(templates)>1
        for dt in offsets:
            altered = {p:shifted(x,dt) for p,x in templates.items()}
            winner,lag,level = rank(np.asarray(xobs,dtype=float),new,altered)
            flags = [f for v,f in options if v==winner]
            print('fitlag',*key,dt,lag,level,int(winner==a.truth),
                  sum(flags),len(flags),flush=True)
"""


def run(repo, job, timing, fixed):
    base = noise737.old.base
    original, generate = noise737.run, base.run
    mix.FRESH = [('noise',7440104)]+previous.flags751.FRESH

    def subset(repo,job):
        seeds = {s for s,_,_ in previous.KEYS}
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert sorted(s for _,s in base.CASES)==sorted(seeds)
        generate(repo,job)

    def score(repo,job):
        helper = replace_once(replay738.HELPER,'return errors, int(event',
                              'return payload, int(event')
        funcs = (mean748.conditional,fit,rank,shifted)
        noise737.old.DRIVER = (helper+''.join(inspect.getsource(f) for f in funcs)
                               +'panel='+repr(sorted(previous.KEYS))+'\noffsets='+repr(previous.OFFSETS)+'\n'
                               +noise737.old.DRIVER)
        noise737.TRIAL += TRIAL
        original(repo,job)

    base.run = subset
    noise737.run = score
    mix.run(repo,job,timing,fixed)


def check(log):
    pending = {(k,d) for k in previous.KEYS for d in previous.OFFSETS}
    groups = {d:[] for d in previous.OFFSETS}
    for line in log.read_text().splitlines():
        if not line.startswith('fitlag '):
            continue
        _,s,a,q,d,l,v,w,c,n = line.split()
        key = int(s),a,int(q)
        pending.remove((key,int(d)))
        exact,clean,total = map(int,(w,c,n))
        assert exact in (0,1) and 0<=clean<=total<=3
        assert (total==0)==(l=='None')==(v=='None')
        if total:
            assert float(v)>0 and abs(int(l))<=24
        if exact:
            assert total and (clean==total if s!='7440104' else clean==0)
        groups[int(d)].append([l==d,exact,not total,exact and clean==total,
                               not exact and clean>0])
    assert not pending
    for d,rows in groups.items():
        print(d,len(rows),*map(sum,zip(*rows)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(Path(sys.argv[2]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
