"""Observe transmit-order 300S soft decisions in the temporary stream observer."""
from pathlib import Path
import sys
import release663 as study
from release663 import require
from verify683 import A,B

OLD = [(t,s) for t,s in study.CASES if '/300S/' in t]
NEW = [(f'clean/300S/hold687-{i}',6870101+i) for i in range(2)]
EXTRA = [('            S.fec_input.insert(S.fec_input.end(), v.begin(), v.end());',r"""
            if (S.blocks_fed==3) {
                MultiModeInterleaver obs(S.codec->config().interleaver);
                if (soft.size()!=720 || v.size()!=360) std::abort();
                std::vector<soft_bit_t> lo(720),hi(720);
                for (size_t i=0;i<720;i++) { lo[i]=i%100; hi[i]=i/100; }
                lo=obs.deinterleave(lo);
                hi=obs.deinterleave(hi);
                const auto d=obs.deinterleave(soft);
                std::fprintf(stderr,"T663 map");
                for (size_t i=0;i<720;i++) {
                    int pos=100*hi[i]+lo[i];
                    if (pos<0 || pos>=720 || d[i]!=soft[pos]) std::abort();
                    std::fprintf(stderr," %d %d",pos,int(d[i]));
                }
                for (size_t i=0;i<360;i++) {
                    int j=4*(i/2)+i%2;
                    if (v[i]!=std::clamp(int(d[j])+d[j+2],-127,127)) std::abort();
                }
                std::fprintf(stderr,"\n");
            }
""")]


def inspect(row,data,lines):
    line, = [s for s in lines if s.startswith('T663 map ')]
    blocks = study.audit(row,data,[s for s in lines if s!=line])
    b = blocks[3]
    require(b['before_finish'] and b['width']==180 and b['decided']==866 and
            (b['offset'],b['end'])==(67,90) and not blocks[2]['bits'],'state')
    values = list(map(int,line.split()[2:]))
    p,x = values[::2],values[1::2]
    require(sorted(p)==list(range(720)) and len(x)==720,'permutation')
    # Ground truth only enters the Python analysis after both decoders return.
    bits = [(v>>j)&1 for v in data for j in range(8)]
    def sign(j,taps):
        return 1-2*(sum(bits[j-k] for k in taps)%2)
    b['pairs'] = [[p[i],x[i]*sign(540+i//4,(A,B)[i%2])] for i in range(720)]
    return blocks


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    study.run(repo,job,cases=OLD+NEW,inspect=inspect,extra=EXTRA)
