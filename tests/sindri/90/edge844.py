"""Locate the 27/9 ideal tie on real 150S stream bytes and retain soft inputs locally."""
from pathlib import Path
from random import Random
import sys

import split839
from check839 import check, read, require
from check689 import changes, decode
from verify831 import receive

SEEDS = (8440101,8440102)
SHIFTS = (9,)
TARGET = 7*90+7


def capture(root):
    # Keep raw soft observations out of the public summary.
    import json
    def observe(*args):
        blocks = []
        ref = receive(*args,soft_sink=blocks)
        print(json.dumps(blocks),file=sys.stderr)
        return ref
    saved = split839.receive
    split839.receive = observe
    try:
        split839.run(root,SEEDS,SHIFTS)
    finally:
        split839.receive = saved


def observations(path,soft):
    inputs = iter(read(soft))
    for r in read(path):
        data = Random(r['seed']).randbytes(240)
        truth = [x>>k&1 for x in data for k in range(8)]
        for arm in ('stock','gain'):
            blocks = next(inputs)
            require(len(blocks)>=22 and all(len(b)==180 for b in blocks),'shape')
            u = sum(blocks[:22],[])
            errors = changes(decode(u)[:1920],truth)
            require(sorted(errors)==r[arm]['errors'],'online stream')
            yield r,arm,u,truth,errors
    require(next(inputs,None) is None,'extra')


def audit(path,soft):
    check(path,SEEDS,SHIFTS)
    for r,arm,_,_,errors in observations(path,soft):
        if r["arm"]=="replacement":
            require(r[arm]["failed"]==[7] and not r[arm]["passed"] and not r[arm]["ok"]
                    and not r["file"][0] and bool(errors),"containment")
        else:
            require(r[arm]["ok"] and not errors and r["file"]==[1,[]],"controls")
        print(r['seed'],r['arm'],arm,'file target',TARGET in r['file'][1],
              'stream target',TARGET in errors,'pass7',7 not in r[arm]['failed'],
              'range',(min(errors),max(errors)) if errors else None)


if __name__=='__main__':
    if sys.argv[1]=='capture':
        capture(Path(sys.argv[2]).resolve())
    else:
        audit(*sys.argv[1:])
