"""Move the channel relative to the block grid on four new 150S payloads."""
from functools import partial
from pathlib import Path
import sys

import onset811 as prior
from onset811 import replace_once, require, snap

CASES = [(f'noise/150S/hold812{shift}-{arm}',seed)
         for seed in range(8120101,8120105) for shift in ('early','late')
         for arm in ('noise','pure')]
STARTS = (252,246,258)


def channel(source,task):
    shift = -4800 if '812early-' in task else 4800
    src = snap.channel(source,task)
    return replace_once(src,'start,end = 254400,283200',
                        f'start,end = {254400+shift},{283200+shift}')


def capture(repo,job):
    extra = list(prior.EXTRA)
    old = ','.join(str(252+i) for i in prior.OFFSETS)
    extra[1] = (extra[1][0],replace_once(prior.ADVANCE,old,','.join(map(str,STARTS))))
    extra[2] = (extra[2][0],replace_once(prior.TRACE,'S.out811.size()!=9',
                                        'S.out811.size()!=4 || S.p!=40'))
    snap.study.run(repo,job,cases=CASES,configure=snap.prior.configure,trace=snap.TRACE,
                   inspect=partial(prior.inspect,count=4),extra=extra,channel=channel,
                   prepare=prior.prepare)


if __name__=='__main__':
    capture(*(Path(x).resolve() for x in sys.argv[1:]))
