"""Asymmetric 12/24 replacement and matched scaled and clean controls."""
from pathlib import Path
import sys

from split839 import run
from check839 import check, read, require

SEEDS = (8400101,8400102)
SHIFTS = (-12,12)


def audit(path):
    check(path,SEEDS,SHIFTS)
    for r in read(path):
        short = 6 if r['shift']<0 else 8
        for k in ('stock','gain'):
            v = r[k]
            bad = [b for b in v['errors'] if short*90//8<=b//8<(short+1)*90//8]
            require(bool(bad and short not in v['failed'])==(short in v['passed']),'short')
            if r['arm']=='replacement':
                print(r['seed'],short,k,'short errors',bad,'short pass',short not in v['failed'])
            else:
                require(v['ok'] and not v['errors'] and r['file']==[1,[]],'control')


if __name__=='__main__':
    if sys.argv[1]=='capture':
        run(Path(sys.argv[2]).resolve(),SEEDS,SHIFTS)
    else:
        audit(sys.argv[1])
