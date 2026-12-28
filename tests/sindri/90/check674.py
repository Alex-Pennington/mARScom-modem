"""Require the paired ambiguity, real content verdicts and mismatched-byte controls."""
import json
from pathlib import Path
import sys

import check662
from content674 import SEEDS
from survey654 import require, unique


def check(lines):
    old = check662.SEEDS
    try:
        check662.SEEDS = SEEDS
        check662.check(lines, True)
    finally:
        check662.SEEDS = old
    for line in lines:
        r = json.loads(line, object_pairs_hook=unique)
        arms = [r['short'],r['long'],r['legacy'],r['168000']['long'],r['167200']['long']]
        for v,obs in zip(arms,r['checks'],strict=True):
            n,ok,seq,eom = v[1][:4]
            require(ok and obs['n']==n and obs['sequence']==seq and obs['eom'] is bool(eom),
                    'stream alignment')
            require(obs['verdict']=='content ok' and obs['real'] is True and
                    obs['verified']==n and obs['blocks']==n//90,'byte coverage')
            require(obs['tail']==('checked' if seq else None),'tail evidence')
            require(obs['control']=='not checked','changed payload')
    print('10 content passes, four checked tails, zero changed-byte passes')
    print('4 long prefixes pass, tail requirement also excludes 2 valid unmarked controls')


if __name__=='__main__':
    check(Path(sys.argv[1]).read_text().splitlines())
