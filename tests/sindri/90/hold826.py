"""Disjoint 150S payloads on the frozen 812 and 813 timing grid."""
from pathlib import Path
import sys

import probe824 as src

CASES = [(t,s) for s in (8260101,8260102) for t,_ in src.CASES]


def inspect(row,data,lines):
    blocks = src.inspect(row,data,lines)
    blocks[7]['truth826'] = [(v>>k)&1 for v in data for k in range(8)]
    return blocks


if __name__=='__main__':
    snap = src.snap
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   channel=src.base.channel,extra=src.EXTRA)
