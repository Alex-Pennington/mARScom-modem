"""I22. Trace coded disagreements across a release, without flush or future verdicts."""
import json
from pathlib import Path
import sys
import release663 as study
from survey654 import require

# Record signed offsets in coded positions. Negative is the nominal block.
# Use the continuous encoder state even when a byte straddles a block.
TAIL = r"""
            ConvEncoder enc670;
            std::fprintf(stderr," |");
            for (size_t j=0; j<n; ++j) {
                const auto g = enc670.encode_bit(S.bits[j]);
                if (j < b*width || j >= (b+2)*width) continue;
                for (int k=0; k<2; ++k) {
                    const auto val = S.fec_input[2*j+k];
                    const long pos = long(2*j+k)-long(2*(b+1)*width);
                    if (!val) std::fprintf(stderr," z%ld",pos);
                    else if ((val<0) != (k ? g.second : g.first))
                        std::fprintf(stderr," %ld",pos);
                }
            }
            std::fprintf(stderr,"\n");
"""
TRACE = study.replace_once(study.TRACE, r'%.9g\n",', r'%.9g",')
TRACE = study.replace_once(TRACE, 'double(r.block_quality_threshold_db));',
                           'double(r.block_quality_threshold_db));'+TAIL)

# 663 and 664 do not store location or partial next-block evidence.
# Target the six wrong passes, paired changes and three count counterexamples.
OLD = study.CASES + [('noise/150S/hold664b-'+str(sd),s)
                     for s,sd in [(6640301,26000),(6640301,32000),(6640302,32000)]]
NEW = [(f'noise/150S/hold670-{sd}',s)
       for s in (6700101,6700102) for sd in (0,26000,32000)]


def configure(task,seed):
    local = 'hold664b' in task or 'hold670' in task
    return (['full','step-full'] if 'hold670' in task else
            ['full'] if local else ['full','step-full','ramp-full']),local,False


def inspect(row,data,lines):
    raw, tails = zip(*(s.split(' |') for s in lines))
    blocks = study.audit(row,data,raw)
    for i,(b,t) in enumerate(zip(blocks,tails,strict=True)):
        if not b['before_finish'] or b['last']:
            continue
        w = b['width']
        extra = min(w,b['decided']-(i+1)*w)
        require(extra>=0, 'undecided')
        miss = [int(x) for x in t.split() if not x.startswith('z')]
        zeros = [int(x[1:]) for x in t.split() if x.startswith('z')]
        allpos = miss+zeros
        require(len(set(allpos))==len(allpos) and
                all(-2*w<=x<2*extra for x in allpos), 'range')
        require(sum(x<0 for x in miss)==b['mismatches'] and
                2*w-sum(x<0 for x in zeros)==b['nonzero'], 'native count')
        b.update(coded=miss,zero=zeros,look=extra)
    return blocks


def run(repo,job,cases=OLD+NEW):
    study.run(repo,job,cases=cases,configure=configure,trace=TRACE,inspect=inspect)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
