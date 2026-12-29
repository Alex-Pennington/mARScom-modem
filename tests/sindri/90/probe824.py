"""Read-only air order, interleaver labels and DFE observations for block 7."""
from pathlib import Path
import sys

import repeats822 as base
from repeats822 import snap, CASES, require

TRACE = r"""
            if (S.blocks_fed==7) {
                if (!S.dfe || S.bf!=36 || S.u!=20 || S.k!=20 || soft.size()!=720)
                    std::abort();
                std::fprintf(stderr,"T663 air824");
                for (int x:soft) std::fprintf(stderr," %d",x);
                std::fprintf(stderr,"\nT663 map824");
                MultiModeInterleaver labels(S.codec->config().interleaver);
                auto lo=soft, hi=soft;
                for (int j=0; j<720; ++j) { lo[j]=j%64; hi[j]=j/64; }
                lo=labels.deinterleave(lo);
                hi=labels.deinterleave(hi);
                for (int j=0; j<720; ++j) std::fprintf(stderr," %d",lo[j]+64*hi[j]);
                std::fprintf(stderr,"\nT663 probe824");
                for (const auto& a:S.eq.probe_frames)
                    if (a[0]>=245*40 && a[0]<=288*40)
                        std::fprintf(stderr," %.17g %.17g %.17g",a[0],a[1],a[2]);
                std::fprintf(stderr,"\n");
            }
"""
anchor, prior = base.repeats685.EXTRA[0]
EXTRA = [(anchor,prior+TRACE)]


def inspect(row,data,lines):
    rest = list(lines)
    obs = {}
    for name,kind in [('air',int),('map',int),('probe',float)]:
        tag, = [s for s in rest if s.startswith('T663 '+name+'824 ')]
        rest.remove(tag)
        obs[name] = list(map(kind,tag.split()[2:]))
    blocks = base.inspect(row,data,rest)
    blocks[7]['obs824'] = obs
    return blocks


def capture(repo,job,cases):
    snap.study.run(repo,job,cases=cases,configure=snap.prior.configure,
                   trace=snap.TRACE,inspect=inspect,channel=base.channel,extra=EXTRA)


if __name__=='__main__':
    capture(*(Path(x).resolve() for x in sys.argv[1:]),CASES)
