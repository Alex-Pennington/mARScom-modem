"""Disjoint noisy 300S challenge. Log raw pre-combine signs for both blocks."""
from pathlib import Path
import sys
import shift689 as prev
from release663 import require, run, TRACE
from trace688 import EXTRA, SHADOW

CASES = [(f'noise/300S/hold690-{delay}',6900101+i)
         for i,delay in enumerate((1200,4800,7200))]
RAW = r"""
            if (S.blocks_fed==3) {
                std::fprintf(stderr,"T663 raw");
                for (auto x:soft) std::fprintf(stderr," %d",int(x));
                std::fprintf(stderr,"\n");
            }
"""


def inspect(row,data,lines):
    raw, = [x for x in lines if x.startswith('T663 raw ')]
    blocks = prev.inspect(row,data,[x for x in lines if x!=raw])
    b = blocks[3]
    b['raw'] = list(map(int,raw.split()[2:]))
    require(len(b['raw'])==720,'input')
    return blocks


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    field,(anchor,code) = EXTRA
    run(repo,job,cases=CASES,channel=prev.delay,trace=TRACE+SHADOW+prev.HISTORY,
        inspect=inspect,extra=[field,(anchor,code+prev.LOG+RAW)])
