"""Separate approximation and noise terms in the known-time seven-sample fit."""
from pathlib import Path
import sys

import split746

STAGES = """
        key = (a.seed,label,rms)
        if key not in pins:
            continue
        full = fitted(xobs, center)
        reference = full[:]
        core = slice(center-3,center+4)
        reference[core] = source[core]
        assert decode(reference) == (set(), 1)
        wrong, clean = decode(full)
        assert (len(wrong),clean) == pins[key]
        region = range(center-8,center+9)
        gain = [abs(math.cos(math.pi*(i-center+1200)/2400)) for i in region]
        ideal = [source[i]*g for i,g in zip(region,gain)]
        pure = [x[i]*g for i,g in zip(region,gain)]
        assert [clamp(v) for v in ideal] == list(y[center-8:center+9])
        previous = set()
        for name,values in [('model',pure),('pre',ideal),('round',y[center-8:center+9]),
                            ('post',xobs[center-8:center+9])]:
            trial = full[:]
            for i,w in enumerate(weights,center-3):
                value = math.fsum(u*v for u,v in zip(w,values,strict=True))
                if name=='model':
                    # Restore the actual pre-fade noise with unit gain.
                    value += source[i]-x[i]
                trial[i] = clamp(value)
            if name=='post':
                assert trial==full
                bad,flag = wrong,clean
            else:
                bad,flag = decode(trial)
            assert flag
            print('stage',*key,name,len(bad),len(bad & wrong),len(bad-previous),
                  len(previous-bad),sum((v-u)**2 for v,u in zip(trial[core],source[core])),
                  flush=True)
            previous = bad
"""


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    split746.SPLIT = STAGES
    split746.run(*(Path(s).resolve() for s in sys.argv[1:]))
