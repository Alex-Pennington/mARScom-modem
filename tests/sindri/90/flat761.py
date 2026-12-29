"""Require lower fitted cost than a flat signal on an identical sample window."""
from pathlib import Path
import sys

import numpy as np

import noise737
import profile760 as prior
from shift656 import replace_once

SEEDS = [7610101,7610102,7610103,7610104]
CONTROLS = ('full','low','short')
ARMS = CONTROLS+('000','015','045','120','270')


def compare(obs):
    result = prior.estimate(obs)
    if result is None:
        return None,None
    loc, minimum = result
    energy = np.square(np.asarray(obs,dtype=float))
    center = prior.valley(energy)
    t = np.arange(center-1440,center+1440)
    g = minimum+(1-minimum)*np.sin(np.pi*np.minimum(abs(t-loc),1200)/2400)
    v = (g*g+.0005**2)/(1+.0005**2)
    y = energy[t]
    cost = len(y)*np.log(np.mean(y/v))+np.log(v).sum()
    flat = len(y)*np.log(np.mean(y))
    return result,float(flat-cost)


def generate(repo,job,cache):
    cache.mkdir()
    base = noise737.old.base
    original = base.run

    def subset(repo,job):
        base.CASES = [r for r in base.CASES if r[1] in SEEDS]
        assert [s for _,s in base.CASES]==SEEDS
        original(repo,job)

    base.run = subset
    noise737.CASES = [('clean' if s%2 else 'noise',s) for s in SEEDS]
    src = replace_once(noise737.old.DRIVER,
        "for label in ['full','low','short','30','early','center','late']:",
        'for label in '+repr(ARMS)+':')
    src = replace_once(src,"floor = .30 if label=='30' else 0","floor = int(label)/1000")
    noise737.old.DRIVER = 'import numpy as np\ncache='+repr(str(cache))+'\n'+src
    prefix,sep,_ = noise737.TRIAL.partition('        coarse, before = locate')
    assert sep
    noise737.TRIAL = prefix+"""
        if rms==4:
            with open(Path(cache)/f'{a.seed}-{label}.npz','xb') as f:
                np.savez(f,observed=xobs)
"""
    noise737.run(repo,job)


def audit(folder,seeds,arms):
    expected = {f'{s}-{arm}.npz' for s in seeds for arm in arms}
    assert {p.name for p in folder.glob('*.npz')}==expected
    for arm in arms:
        for seed in seeds:
            with np.load(folder/f'{seed}-{arm}.npz',allow_pickle=False) as f:
                result,gap = compare(f['observed'])
            print(seed,arm,None if result is None else result[0]-19516,
                  None if result is None else result[1],gap,int(gap is not None and gap>0))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    if sys.argv[1]=='generate':
        generate(*(Path(s).resolve() for s in sys.argv[2:]))
    else:
        audit(Path(sys.argv[1]),prior.SEEDS,prior.LABELS)
        audit(Path(sys.argv[2]),SEEDS,ARMS)
