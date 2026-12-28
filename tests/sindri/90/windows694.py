"""Full streaming input history for the 300S overlapping-window challenge."""
from pathlib import Path
import sys
import interval687
import release663 as study
from release663 import replace_once, require

CASES = [(f'noise/300S/hold694-{sigma}-{shift}',6940101+2*i+j)
         for i,sigma in enumerate((900,9000)) for j,shift in enumerate((7200,8400))]
anchor,observe = interval687.EXTRA[0]
observe = replace_once(observe,'if (S.blocks_fed==3)', 'if (S.blocks_fed<12)')
TRACE = study.TRACE + r"""
        if (b==10) {
            if (S.bits.size()!=2126 || S.fec_input.size()!=4320) std::abort();
            std::fprintf(stderr,"T663 final %ld",long(S.eom_bit));
            for (auto x:S.bits) std::fprintf(stderr," %d",int(x));
            std::fprintf(stderr,"\n");
        }
"""


def shift_input(source,task):
    sigma,shift = map(int,task.split('-')[-2:])
    require(sigma in (900,9000) and shift in (7200,8400),'challenge')
    source = replace_once(source,'rng.gauss(0,900)',f'rng.gauss(0,{sigma})')
    mark = '        turn,mid,late = positions(a,len(y))'
    return replace_once(source,mark,mark+f'''
        assert fs==48000 and turn+{shift}+fs//20<mid
        turn += {shift}''')


def inspect(row,data,lines):
    maps = [list(map(int,x.split()[2:])) for x in lines if x.startswith('T663 map ')]
    last, = [x for x in lines if x.startswith('T663 final ')]
    blocks = study.audit(row,data,[x for x in lines if not x.startswith(('T663 map ','T663 final '))])
    require(len(blocks)==11 and len(maps)==12 and len(data)==240,'inventory')
    p = maps[0][::2]
    require(sorted(p)==list(range(720)) and all(len(v)==1440 and v[::2]==p
            for v in maps),'constant interleaver')
    marker,*bits = map(int,last.split()[2:])
    require(len(bits)==2126 and set(bits)=={0,1},'native history')
    require(all(b['before_finish'] and b['decided']==(i+2)*180-34 and
                b['width']==180 and b['last']==(i==10) for i,b in enumerate(blocks)),'timing')
    blocks[-1].update(marker=marker,native=bits,positions=p,soft=[v[1::2] for v in maps])
    return blocks


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    study.run(repo,job,cases=CASES,channel=shift_input,trace=TRACE,
              inspect=inspect,extra=[(anchor,observe)])
