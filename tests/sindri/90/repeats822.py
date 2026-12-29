"""Trace the four signed inputs to each combined metric on the 821 contrasts."""
from pathlib import Path
import sys

import repeats685
import shift812
import center813
from taps810 import snap, require

CASES = [(task,s) for task,s in center813.CASES+shift812.CASES if s==8120104]


def inspect(row,data,lines):
    rep, = [x for x in lines if x.startswith('T663 repeats ')]
    raw = list(map(int,rep.split()[2:]))
    require(len(raw)==720,'repeat count')
    b = snap.inspect(row,data,[x for x in lines if x!=rep])
    b[7]['raw822'] = raw
    return b


def channel(source,task):
    return (snap.channel if 'hold813' in task else shift812.channel)(source,task)


if __name__=='__main__':
    snap.study.run(*(Path(x).resolve() for x in sys.argv[1:]),cases=CASES,
                   configure=snap.prior.configure,trace=snap.TRACE,inspect=inspect,
                   channel=channel,extra=repeats685.EXTRA)
