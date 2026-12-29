"""Integrate nuisance noise levels on the same windows as 742."""
import inspect
from pathlib import Path
import sys

import likelihood742 as prior
import noise737
from shift656 import replace_once

FRESH = [('clean' if k % 2 else 'noise', 7430100+k) for k in range(1, 5)]


def choose(pcm, initial, banks):
    if initial is None:
        return None, None
    y = np.asarray(pcm[initial-32:initial+33], dtype=float)
    ranked = []
    for k in banks[0]:
        scores = []
        for bank in banks:
            white, logdet = bank[k]
            z = white@y
            scores.append(-.5*(z@z+logdet))
        # The common prior 1/6 cancels between all candidate locations.
        score = -2*float(np.logaddexp.reduce(scores))
        ranked.append((score, abs(k), k))
    ranked.sort()
    return initial+ranked[0][2], ranked[1][0]-ranked[0][0]


def run(repo, job, timing, saved):
    prior.check(timing, saved)
    pins = {}
    for line in saved.read_text().splitlines():
        if line.startswith('fit '):
            _,seed,name,rms,c,a,b,_ = line.split()
            pins[int(seed),name,int(rms)] = [None if v=='None' else int(v) for v in (c,a,b)]
    assert len(pins)==170 and not {s for _,s in FRESH}.intersection(s for s,_,_ in pins)
    noise737.CASES = noise737.CASES+prior.FRESH+FRESH
    family = replace_once(inspect.getsource(prior.models), 'def models():',
                          'def variant(pre, post):')
    family = replace_once(family, '900**2*eye', 'pre**2*eye')
    family = replace_once(family, '4**2*eye', '(post**2+1/12)*eye')
    # At the quantization floor the condition number reaches 1.07e7.
    family = replace_once(family, 'atol=1e-10, rtol=0)', '''atol=1e-9 if pre==post==0 else 1e-10, rtol=0)
        np.testing.assert_allclose(white@lower, eye, atol=1e-10, rtol=0)''')
    noise737.old.DRIVER = ('import numpy as np\npins='+repr(pins)+'\n'
                           +inspect.getsource(prior.models)+inspect.getsource(prior.select)
                           +family+inspect.getsource(choose)+'fixed=models()\n'
                           +'banks=[variant(p,q) for p in (0,900) for q in (0,1,4)]\n'
                           +noise737.old.DRIVER)
    prefix, mark, _ = noise737.TRIAL.partition('        def offset(t):')
    assert mark
    noise737.TRIAL = prefix+"""
        key = a.seed,label,rms
        old, _ = select(xobs, after, fixed)
        if key in pins:
            assert pins[key] == [center,after,old]
        new, gap = choose(xobs, after, banks)
        print('fit',*key,center,after,new,gap,flush=True)
        print('pair',*key,center,old,new,flush=True)
"""
    noise737.run(repo, job)


def check(timing, log):
    prior.FRESH = prior.FRESH+FRESH
    prior.check(timing, log)
    lines = log.read_text().splitlines()
    fits = [r.split()[1:] for r in lines if r.startswith('fit ')]
    pairs = [r.split()[1:] for r in lines if r.startswith('pair ')]
    groups = {}
    for fit, pair in zip(fits, pairs, strict=True):
        seed,name,rms,c,old,new = pair
        assert fit[:4] == pair[:4] and new == fit[5]
        assert (old=='None') == (new=='None')
        if c!='None':
            groups.setdefault((seed[:3], rms), []).append((old==c,new==c))
    for key, data in groups.items():
        print('fixed vs mixture',*key,'gains/losses',
              sum(b and not a for a,b in data),sum(a and not b for a,b in data))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='check':
        check(*(Path(s) for s in sys.argv[2:]))
    else:
        run(*(Path(s).resolve() for s in sys.argv[1:]))
