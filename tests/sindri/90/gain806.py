"""Isolate amplitude at the DFE input in a temporary streaming observer."""
from pathlib import Path
import sys

import survivor802 as snap
from fresh803 import FRESH
from check683 import require

EXTRA = r"""
        if (S.blocks_fed==7) {
            if (f0!=252 || f1!=288 || !S.dfe || S.data_base || S.eof) std::abort();
            for (float factor : {0.5f,1.f,2.f}) {
                auto input806 = S.pcv();
                for (size_t i=f0*S.p;i<f1*S.p;++i) input806.at(i)*=factor;
                FrameDfe copy806(S.u,S.k,S.bf,S.br.preamble_symbols,S.cfg.use_nlms,
                                 S.pre_data,std::numeric_limits<int>::max(),
                                 tracking_dfe_step(S.mcfg));
                FrameDfeOutput eq806;
                copy806.advance(input806,false,eq806);
                if (eq806.symbols.size()<f1*S.p) std::abort();
                std::vector<soft_bit_t> alt806;
                S.codec->demap_frames(eq806.symbols,f0,f1,S.phase_offset,opts,alt806);
                if (factor==1 && (alt806!=soft || eq806.symbols!=E)) std::abort();
                auto u806 = S.codec->block_viterbi_input(alt806);
                std::fprintf(stderr,"T663 gain %d",int(2*factor));
                for (auto x:u806) std::fprintf(stderr," %d",int(x));
                std::fprintf(stderr,"\n");
            }
        }
"""


def inspect(row,data,lines):
    gains = [list(map(int,l.split()[2:])) for l in lines if l.startswith('T663 gain ')]
    require([x[0] for x in gains]==[1,2,4] and all(len(x)==181 for x in gains),'gain')
    blocks = snap.inspect(row,data,[l for l in lines if not l.startswith('T663 gain ')])
    require(gains[1][1:]==blocks[7]['snapshot']['soft'][1260:1440], 'unity')
    blocks[7]['trial'] = [x[1:] for x in gains]
    return blocks


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=FRESH,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   extra=[('        stream_feed_soft(soft);',EXTRA)],channel=snap.channel)
