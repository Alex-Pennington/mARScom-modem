"""Disjoint 300S timing challenge. Preserve the 688 replay, log adjacent inputs."""
from pathlib import Path
import sys

import release663 as study
import trace688
from release663 import require, replace_once

CASES = [(f'clean/300S/hold689-{delay}',6890101+i)
         for i,delay in enumerate((1200,4800,7200))]
LOG = r"""
            if (S.blocks_fed==4) {
                if (soft.size()!=720 || v.size()!=360) std::abort();
                std::fprintf(stderr,"T663 next");
                for (auto x:soft) std::fprintf(stderr," %d",int(x));
                std::fprintf(stderr,"\n");
            }
"""
HISTORY = r"""
        if (b==3) {
            std::fprintf(stderr,"T663 history");
            for (auto x:S.fec_input) std::fprintf(stderr," %d",int(x));
            std::fprintf(stderr,"\n");
        }
"""


def delay(source,task):
    samples = int(task.rsplit('-',1)[1])
    require(samples in (1200,4800,7200),'offset')
    anchor = '        turn,mid,late = positions(a,len(y))'
    return replace_once(source,anchor,anchor+f'''
        assert fs==48000 and turn+{samples}+fs//20<mid
        turn += {samples}''')


def inspect(row,data,lines):
    history, = [x for x in lines if x.startswith('T663 history ')]
    following, = [x for x in lines if x.startswith('T663 next ')]
    blocks = trace688.inspect(row,data,[x for x in lines if x not in (history,following)])
    b = blocks[3]
    b['history'] = list(map(int,history.split()[2:]))
    b['next'] = list(map(int,following.split()[2:]))
    require(len(b['history'])==1800 and len(b['next'])==720,'scope')
    return blocks


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    field,(anchor,code) = trace688.EXTRA
    study.run(repo,job,cases=CASES,channel=delay,trace=study.TRACE+trace688.SHADOW+HISTORY,
              inspect=inspect,extra=[field,(anchor,code+LOG)])
