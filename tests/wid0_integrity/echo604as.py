# SPDX-License-Identifier: GPL-3.0-or-later
"""Distinguish an echoed teacher from a distinct union proposal."""
from repair604ar import Path,sys,roster,run,TemporaryDirectory,pack

SWITCHES = {4808273:7,4802051:1,4802654:4,4901327:0,4906577:4,4903793:1,4903389:8}


def distinct(first,refined,a,b,out):
    return a==b and a not in (first,refined,out)


def report(root,exe):
    seen = set()
    for order,_,_,_,r in roster(root):
        if not r or r[0][0] not in SWITCHES:
            continue
        t,truth,pair = r
        seed = t[0]
        j = SWITCHES[seed]
        seen.add(seed)
        with TemporaryDirectory() as d:
            _,(_,ref,arms),log = run(t,order,Path(d)/'wave',exe=exe)
        assert ref==truth and arms==[a[:8]+a[-1:] for a in pair]
        block = [x.split() for x in log if x.startswith('Stage 0 ')][j]
        assert block[2] in [x.split()[2] for x in log if x.startswith('Entered 0 ')]
        first,refined,a,b,out = map(int,block[-5:])
        assert a==b and a!=out and out==pack(arms[0][-1],j)
        target = pack(truth,j)
        print(seed,j,'distances',[(a^w).bit_count() for w in (first,refined)],
              'eligible',distinct(first,refined,a,b,out),
              'errors',(out^target).bit_count(),(a^target).bit_count(),flush=True)
    assert seen==set(SWITCHES)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(*map(Path,sys.argv[1:]))
