"""Challenge the near-tie rule with additional unsaturated 150S controls."""
from pathlib import Path
import sys
from reliability683 import run, channel, require
from release663 import replace_once

OLD = [('noise/150S/hold684-noise',s) for s in (6750101,6750102,6760102,6760103)]
FRESH = [(f'noise/150S/hold684{sd}-{arm}',s) for s in range(6840101,6840105)
         for sd in (30,32) for arm in ('noise','pure')]


def transform(source,task):
    raw = channel(source,task)
    if 'hold68430-' in task:
        raw = replace_once(raw,'rng.gauss(0,32000)','rng.gauss(0,30000)')
    require('same_power(mix)' in raw,'level transform')
    return raw


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    run(repo,job,OLD+FRESH,transform)
