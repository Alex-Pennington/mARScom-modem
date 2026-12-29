"""150S decoder snapshot at release, with independent full-history replay."""
from pathlib import Path
import sys

from check683 import require
from repeats685 import WRONG, EXACT, channel, prior, study

CASES = [WRONG[3], WRONG[7], *EXACT]
TRACE = prior.TRACE + r"""
        if (b==7) {
            if (S.bits.size()!=776 || S.fec_input.size()!=1620) std::abort();
            ViterbiDecoder::Config config;
            config.traceback_length=811;
            ViterbiDecoder full(config);
            std::fprintf(stderr,"T663 history");
            for (auto v:S.fec_input) std::fprintf(stderr," %d",int(v));
            for (auto v:S.bits) std::fprintf(stderr," %d",int(v));
            for (int i=0;i<810;++i) {
                full.decode_soft(S.fec_input[2*i],S.fec_input[2*i+1]);
                for (int j=0;j<64;++j) std::fprintf(stderr," %d",full.path_metric(j));
            }
            for (auto v:full.flush_decoder()) std::fprintf(stderr," %d",int(v));
            std::fprintf(stderr,"\n");
        }
"""


def inspect(row,data,lines):
    line, = [x for x in lines if x.startswith('T663 history ')]
    blocks = prior.inspect(row,data,[x for x in lines if x!=line])
    values = list(map(int,line.split()[2:]))
    require(len(values)==1620+776+810*64+810 and len(data)*8>=810, 'trace')
    blocks[7]['snapshot'] = dict(soft=values[:1620], emitted=values[1620:2396],
                                metrics=values[2396:-810], full=values[-810:],
                                truth=[data[j//8]>>(j%8)&1 for j in range(810)])
    return blocks


def capture(repo,job,cases=CASES):
    study.run(Path(repo).resolve(),Path(job).resolve(),cases=cases,configure=prior.configure,
              trace=TRACE,inspect=inspect,channel=channel)


if __name__=='__main__':
    capture(*sys.argv[1:])
