"""150S DFE tap history in the observer only. No changes to the stock receiver."""
from pathlib import Path
import json
import subprocess
import sys

import release663 as study
from release663 import replace_once, require

SEEDS = (6700101,6750101,6750102)
NAMES = ('intact','clip','scaled','linear','gain','rms')
FRAMES = (250,260,280,286,287,288,289,290,294,300,322)
TAPS = r"""
            if (watch675 && (FRAME_FILTER)) {
                std::fprintf(stderr,"T663 taps %d",frame_);
                for (const auto& taps : {dfe_.ff_taps(), dfe_.fb_taps()})
                    for (auto t : taps)
                        std::fprintf(stderr," %.9g %.9g",double(t.real()),double(t.imag()));
                std::fprintf(stderr,"\n");
            }
""".replace('FRAME_FILTER',' || '.join(f'frame_=={f}' for f in FRAMES))


def patches(repo):
    header = 'third_party/m110-modem/src/equalizer/frame_dfe.h'
    h = subprocess.check_output(['git','-C',repo,'show',study.base.PIN+':'+header],text=True)
    h = replace_once(h,'class FrameDfe {\npublic:', 'class FrameDfe {\npublic:\n    bool watch675=false;')
    h = replace_once(h,'            idx_ += pattern_len;',TAPS+'            idx_ += pattern_len;')
    # Inline before the guarded include only in extent659.cpp, never in stock.
    return [('#include "equalizer/frame_dfe.h"',h+'\n'),
            ('            if (S.dfe) S.dfe->advance(', '            if (S.dfe) S.dfe->watch675=true;\n')]


CHANNEL = """
        assert fs==48000 and positions(a,len(x))[0]==283286
        y = x[:]
        start,end = 254400,283200
        clean = x[start:end]
        mix = [s+rng.gauss(0,32000) for s in clean]
        scale = .16
        def power(v):
            return sum(s*s for s in v)/len(v)
        match = scale*math.sqrt(power(mix)/power(clean))
        clipped = list(map(clamp,mix))
        v = dict(intact=clean,clip=clipped,scaled=[scale*s for s in clipped],
                 linear=[scale*s for s in mix],gain=[scale*s for s in clean],
                 rms=[match*s for s in clean])[NAME]
        assert max(abs(round(s)) for s in v)<=32767
        y[start:end] = array.array('h',map(round,v))
        Path('level').write_text(json.dumps([math.sqrt(power(y[start:end])),
            sum(abs(round(s))>32767 for s in mix),match,sha(y[:start].tobytes()),sha(y[end:].tobytes())]))
        return y"""


def channel(source,task):
    name = task.split('-')[-1]
    require(name in NAMES,'unknown arm')
    source = replace_once(source,"        return array.array('h',(clamp(v+rng.gauss(0,900)) for v in x))",
                          CHANNEL.replace('NAME',repr(name)))
    # Positive witness and channel generation are isolated in the pinned driver.
    return source


def inspect(row,data,lines):
    taps,raw = {},[]
    for line in lines:
        if line.startswith('T663 taps '):
            _,_,f,*values = line.split()
            require(len(values)==32 and f not in taps,'tap vector')
            taps[f] = list(map(float,values))
        elif line.startswith('T663 level '):
            level = json.loads(line[11:])
        else:
            raw.append(line)
    require(tuple(map(int,taps))==FRAMES,'stream DFE coverage')
    blocks = study.audit(row,data,raw)
    blocks[7].update(taps=taps,level=level)
    return blocks


def run(repo,job,seeds=SEEDS,names=NAMES,transform=channel,*,roster=None,arms=None,
        trace=study.TRACE,observer=inspect):
    cases = roster or [(f'noise/150S/hold675-{name}',s) for s in seeds for name in names]
    old = study.COMPARE
    try:
        study.COMPARE = replace_once(old,'        with Path(\'trace\')',
            """        lines.append('T663 level '+Path('level').read_text())
        with Path('trace')""")
        study.run(repo,job,cases=cases,arms=arms or ['full','step-full'],extra=patches(repo),
                  inspect=observer,trace=trace,channel=transform)
    finally:
        study.COMPARE = old


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
