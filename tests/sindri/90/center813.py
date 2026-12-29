"""Missing centered exposure controls for the shifted 812 payloads."""
from pathlib import Path
import sys

from taps810 import snap

CASES = [(f'noise/150S/hold813-{arm}',seed)
         for seed in range(8120101,8120105) for arm in ('noise','pure')]


def inspect(row,data,lines):
    b = snap.inspect(row,data,lines)
    b[7]['truth813'] = [(v>>k)&1 for v in data for k in range(8)]
    return b


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   channel=snap.channel)
