"""Capture only the probe scores available at stream block 7 creation."""
from pathlib import Path
import sys
import track675
from level676 import channel
from survey654 import require

SEEDS = (6700101,6760101,6770101,6770102)
ARMS = ('pure','noise','replacement')
ROSTER = [(f'noise/150S/hold677-{k}',s) for s in SEEDS for k in ARMS]
TRACE = track675.study.TRACE + r"""
        if (b == 7) {
            const auto sn = frame_snr(E, S.mcfg, fb1, from_dfe, S.bf, S.eq.probe_frames, fb0);
            std::fprintf(stderr,"T663 scores %d %d %zu %zu",int(from_dfe),
                         int(S.mcfg.symbol_repetition),fb0,fb1);
            for (size_t j=fb0; j<fb1; ++j) std::fprintf(stderr," %.17g",sn.at(j));
            std::fprintf(stderr,"\n");
        }
"""


def inspect(row,data,lines):
    scores = [s for s in lines if s.startswith('T663 scores ')]
    require(len(scores)==1,'probe record')
    blocks = track675.inspect(row,data,[s for s in lines if s not in scores])
    blocks[7]['scores'] = list(map(float,scores[0].split()[2:]))
    return blocks


if __name__=='__main__':
    track675.run(*(Path(x).resolve() for x in sys.argv[1:]),roster=ROSTER,arms=['full'],
                 transform=channel,trace=TRACE,observer=inspect)
