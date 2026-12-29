"""Factorial attribution of central interpolation and outer inversion errors."""
import inspect
from pathlib import Path
import sys

import fit740
import noise737
import replay738

# Expected wrong bits at known timing and clean status, from 745.
PINS = {(7420102,'early',4): (1,1), (7420102,'late',4): (0,1),
        (7420104,'late',4): (1,1), (7420104,'early',1): (0,1)}

SPLIT = """
        key = (a.seed,label,rms)
        if key not in pins:
            continue
        candidate = fitted(xobs, center)
        inside = slice(center-3,center+4)
        outer_damage = candidate[:]
        outer_damage[inside] = source[inside]
        inner_damage = source[:]
        inner_damage[inside] = candidate[inside]
        assert len({sha(z.tobytes()) for z in (source,candidate,outer_damage,inner_damage)})==4
        orig, co = decode(source)
        assert not orig and co
        both, cb = decode(candidate)
        assert (len(both), cb) == pins[key]
        outside, cx = decode(outer_damage)
        inside_only, ci = decode(inner_damage)
        print('split',*key,len(both),len(outside),len(inside_only),
              len(outside & both),len(inside_only & both),
              len(outside-both),len(inside_only-both),cb,cx,ci,flush=True)
"""


def run(repo, job):
    kernel, _ = fit740.design()
    noise737.old.DRIVER = (replay738.HELPER+inspect.getsource(fit740.fitted)
                           +'weights='+repr(kernel.tolist())+'\npins='+repr(PINS)+'\n'
                           +noise737.old.DRIVER)
    prefix, mark, _ = noise737.TRIAL.partition('        coarse, before = locate')
    assert mark
    noise737.TRIAL = prefix+SPLIT
    base = noise737.old.base
    generate = base.run
    seeds = sorted({s for s,_,_ in PINS})
    noise737.CASES = [('noise',s) for s in seeds]

    def subset(repo, job):
        base.CASES = [r for r in base.CASES if r[1] in seeds]
        assert [s for _,s in base.CASES]==seeds
        generate(repo, job)

    base.run = subset
    noise737.run(repo, job)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    run(*(Path(s).resolve() for s in sys.argv[1:]))
