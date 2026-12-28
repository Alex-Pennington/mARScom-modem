"""Record signed decoder evidence at block 7 release, before finish."""
from pathlib import Path
import sys
import release663 as study
from level676 import channel
from survey654 import require

OLD = [(f'noise/150S/hold683-{arm}', s) for s,arm in
       [(6700101,'noise'),(6760101,'noise'),(6770101,'noise'),(6770102,'noise'),
        (6640301,'clip'),(6760101,'clip')]]
SPARSE = [('noise/150S/2',7000025)]
FRESH = [(f'noise/150S/hold683-{arm}',s) for s in (6830101,6830102,6830103)
         for arm in ('clip','noise','pure')]
TRACE = study.TRACE + r"""
        if (b==7) {
            const size_t width = static_cast<size_t>(S.ib);
            const size_t n = std::min(S.bits.size(), S.fec_input.size()/2);
            ConvEncoder enc683;
            std::fprintf(stderr,"T663 signed");
            for (size_t j=0; j<n; ++j) {
                const auto g = enc683.encode_bit(S.bits[j]);
                if (j < b*width) continue;
                for (int k=0; k<2; ++k) {
                    int v = S.fec_input[2*j+k];
                    std::fprintf(stderr," %d",(k ? g.second : g.first) ? -v : v);
                }
            }
            std::fprintf(stderr,"\n");
        }
"""


def inspect(row,data,lines):
    tag = 'T663 signed '
    record, = [l for l in lines if l.startswith(tag)]
    blocks = study.audit(row,data,[l for l in lines if not l.startswith(tag)])
    b = blocks[7]
    u = list(map(int,record.split()[2:]))
    require(b['width']==90 and b['decided']==776 and b['before_finish'] and
            not b['last'] and len(u)==292 and (b['offset'],b['end'])==(78,90),'coverage')
    require(sum(x<0 for x in u[:180])==b['mismatches'] and
            sum(x!=0 for x in u[:180])==b['nonzero'],'re-encoding')
    b['signed'] = u
    return blocks


def configure(task,seed):
    return (['full','step-full'] if seed==7000025 else ['full']),False,False


def transform(source,task):
    return source if task=='noise/150S/2' else channel(source,task)


def run(repo,job,roster=OLD+SPARSE+FRESH,transformer=transform):
    study.run(repo,job,cases=roster,configure=configure,channel=transformer,
              trace=TRACE,inspect=inspect)


if __name__=='__main__':
    run(*(Path(x).resolve() for x in sys.argv[1:]))
