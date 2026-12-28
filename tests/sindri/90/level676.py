"""Restore quantized 150S inputs, holding the underlying realization fixed."""
from pathlib import Path
import sys

from track675 import SEEDS, CHANNEL, run, replace_once, require

FRESH = (6760101,6760102,6760103)
MATCH = ('restored','pure','noise')
ROSTER = [(f'noise/150S/hold676-{k}',s) for s in SEEDS+FRESH
          for k in (MATCH if s in SEEDS else ('intact','clip','scaled')+MATCH)]

CONTROL = """
        def render(values):
            assert max(abs(round(s)) for s in values)<=32767
            return array.array('h',map(round,values))
        scaled = render([scale*s for s in clipped])
        restored = [clamp(s/scale) for s in scaled]
        delta = max(abs(s-t) for s,t in zip(restored,clipped))
        assert delta<=4
        def same_power(ref):
            ratio = math.sqrt(power(scaled)/power(ref))
            return render([ratio*s for s in ref])
        if NAME=='replacement':
            v = same_power([a-b for a,b in zip(mix,clean)])
        else:
            v = dict(intact=clean,clip=clipped,scaled=scaled,restored=restored,
                     pure=same_power(clean),noise=same_power(mix))[NAME]
        def digest(block):
            return sha(x[:start].tobytes()+array.array('h',block).tobytes()+x[end:].tobytes())
        refs = [digest(clipped),digest(scaled),delta]
"""


def channel(source,task):
    k = task.split('-')[-1]
    begin = CHANNEL.index('        v = dict')
    end = CHANNEL.index('        assert max',begin)
    body = CHANNEL[:begin]+CONTROL+CHANNEL[end:]
    body = replace_once(body,'sha(y[end:].tobytes())','sha(y[end:].tobytes()),*refs')
    require(k in MATCH+('intact','clip','scaled','replacement'),'unknown treatment')
    return replace_once(source,"        return array.array('h',(clamp(v+rng.gauss(0,900)) for v in x))",
                        body.replace('NAME',repr(k)))


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]),roster=ROSTER,arms=['full'],transform=channel)
