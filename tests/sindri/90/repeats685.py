"""Observe the four soft repeats behind each 150S block 7 decoder input."""
from pathlib import Path
import sys

import reliability683 as prior
import rival684
import release663 as study
from release663 import require, replace_once

WRONG = prior.OLD[:4] + rival684.OLD + [
    (f'noise/150S/hold684{sd}-noise',6840103) for sd in (30,32)]
EXACT = [('noise/150S/hold683-noise',6830102),
         ('noise/150S/hold68432-noise',6840102),
         ('noise/150S/hold68430-noise',6840104)]
ROSTER = WRONG + EXACT + prior.SPARSE

OBSERVE = r"""
            if (S.blocks_fed==7) {
                MultiModeInterleaver observer(S.codec->config().interleaver);
                const auto d = observer.deinterleave(soft);
                if (d.size()!=720 || v.size()!=180) std::abort();
                std::fprintf(stderr,"T663 repeats");
                for (size_t i=0; i<180; ++i) {
                    int sum = 0;
                    for (int k=0; k<4; ++k) {
                        int x = d[(i/2)*8 + i%2 + 2*k];
                        sum += x;
                        std::fprintf(stderr," %d",x);
                    }
                    if (v[i]!=std::clamp(sum,-127,127)) std::abort();
                }
                std::fprintf(stderr,"\n");
            }
"""
EXTRA = [('            S.fec_input.insert(S.fec_input.end(), v.begin(), v.end());',OBSERVE)]
TRACE = replace_once(prior.TRACE,
    'std::fprintf(stderr," %d",(k ? g.second : g.first) ? -v : v);',
    'int sign = (k ? g.second : g.first) ? -1 : 1;\n'
    '                    std::fprintf(stderr," %d %d",sign*v,sign);')


def inspect(row,data,lines):
    repeats, = [x for x in lines if x.startswith('T663 repeats ')]
    signed, = [x for x in lines if x.startswith('T663 signed ')]
    fields = list(map(int,signed.split()[2:]))
    raw = list(map(int,repeats.split()[2:]))
    values, signs = fields[::2],fields[1::2]
    require(len(raw)==720 and len(signs)==292 and all(abs(v)==1 for v in signs),'shape')
    original = 'T663 signed '+' '.join(map(str,values))
    blocks = prior.inspect(row,data,[original if x==signed else x for x in lines if x!=repeats])
    groups = [[signs[i]*v for v in raw[4*i:4*i+4]] for i in range(180)]
    require([max(-127,min(127,sum(g))) for g in groups]==values[:180],'native reconstruction')
    blocks[7]['repeats'] = groups
    return blocks


def channel(source,task):
    return (rival684.transform if 'hold684' in task else prior.transform)(source,task)


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    study.run(repo,job,cases=ROSTER,configure=prior.configure,trace=TRACE,
              inspect=inspect,extra=EXTRA,channel=channel)
