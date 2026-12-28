"""Independent, higher noise 300S challenge of repeat agreement."""
from pathlib import Path
import sys
import joint690 as base
from release663 import replace_once, run, TRACE
from trace688 import EXTRA, SHADOW

CASES = [(f'noise/300S/hold692-{delay}',6920101+i)
         for i,delay in enumerate((0,3600,6000,8400))]


def delay(source,task):
    shift = dict(zip((t for t,_ in CASES),(0,3600,6000,8400),strict=True))[task]
    source = replace_once(source,'rng.gauss(0,900)','rng.gauss(0,9000)')
    anchor = '        turn,mid,late = positions(a,len(y))'
    return replace_once(source,anchor,anchor+f'''
        assert fs==48000 and turn+{shift}+fs//20<mid
        turn += {shift}''')


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    field,(anchor,code) = EXTRA
    run(repo,job,cases=CASES,channel=delay,trace=TRACE+SHADOW+base.prev.HISTORY,
        inspect=base.inspect,extra=[field,(anchor,code+base.prev.LOG+base.RAW)])
