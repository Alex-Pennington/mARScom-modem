"""Blind 300S sign interval and shadow traceback at the native release."""
from pathlib import Path
import sys

import interval687 as prior
from release663 import run, TRACE

CASES = [(f'{ch}/300S/hold688-{i}',6880101+i)
         for i,ch in enumerate(('clean','noise','clean','noise'))]
EXTRA = [('        std::vector<soft_bit_t> fec_input;',
          '        std::vector<soft_bit_t> observed688;\n'),
         (prior.EXTRA[0][0], '            if (S.blocks_fed==3) S.observed688=soft;\n'
          +prior.EXTRA[0][1])]

SHADOW = r"""
        if (b==3) {
            if (S.bits.size()!=866 || S.fec_input.size()!=1800 ||
                S.observed688.size()!=720 || S.ib!=180) std::abort();
            ConvEncoder enc688;
            std::vector<soft_bit_t> signs;
            for (size_t j=0; j<720; ++j) {
                auto g=enc688.encode_bit(S.bits[j]);
                if (j>=540) for (int k=0; k<2; ++k) {
                    signs.push_back(g.first ? -1 : 1);
                    signs.push_back(g.second ? -1 : 1);
                }
            }
            MultiModeInterleaver obs688(S.codec->config().interleaver);
            signs=obs688.interleave(signs);
            int total=0, high=0, begin=0, cost=0, lo=0, hi=0;
            for (int i=0; i<720; ++i) {
                total+=signs[i]*S.observed688[i];
                // Increasing begin and end preserve first ties.
                if (total-high<cost) { cost=total-high; lo=begin; hi=i+1; }
                if (total>high) { high=total; begin=i+1; }
            }
            // Negate in wide arithmetic before combining and limiting.
            auto d=obs688.deinterleave(S.observed688);
            std::vector<soft_bit_t> flip(720,1);
            if (hi-lo>=90) for (int i=lo;i<hi;++i) flip[i]=-1;
            flip=obs688.deinterleave(flip);
            auto alt=S.fec_input;
            for (int i=0;i<360;++i) {
                int j=4*(i/2)+i%2;
                alt[1080+i]=std::clamp(d[j]*flip[j]+d[j+2]*flip[j+2],-127,127);
            }
            static_assert(ViterbiDecoder::TRACEBACK_LENGTH==35);
            ViterbiDecoder baseline, shadow;
            std::fprintf(stderr,"T663 replay %d %d %d",cost,lo,hi);
            for (int i=0;i<900;++i) {
                int a=baseline.decode_soft(S.fec_input[2*i],S.fec_input[2*i+1]);
                int c=shadow.decode_soft(alt[2*i],alt[2*i+1]);
                if (i<34) { if (a!=-1 || c!=-1) std::abort(); continue; }
                if (a!=S.bits[i-34] || c<0 || c>1) std::abort();
                if (a!=c) std::fprintf(stderr," %d",i-34);
            }
            std::fprintf(stderr,"\n");
        }
"""


def inspect(row,data,lines):
    record, = [x for x in lines if x.startswith('T663 replay ')]
    blocks = prior.inspect(row,data,[x for x in lines if x!=record])
    blocks[3]['replay'] = list(map(int,record.split()[2:]))
    return blocks


if __name__=='__main__':
    repo,job = (Path(x).resolve() for x in sys.argv[1:])
    run(repo,job,cases=CASES,trace=TRACE+SHADOW,inspect=inspect,extra=EXTRA)
