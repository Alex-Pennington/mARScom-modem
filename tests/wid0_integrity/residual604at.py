# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify whether the shadow target was the only damaged stock word."""
from hold604at import select
from repair604ar import Path,sys,roster,score,pack
from echo604as import SWITCHES


def mismatches(row):
    t,truth,(stock,_) = row
    assert stock[:4]==[1,1,1,len(truth)*4] and len(stock[-1])==len(truth)
    assert len(truth)%10==0
    return {j:n for j in range(len(truth)//10)
            if (n:=(pack(truth,j)^pack(stock[-1],j)).bit_count())}


def report(root):
    seen = set()
    for _,_,label,_,r in roster(root):
        if r is not None:
            seed = r[0][0]
            assert seed not in seen
            seen.add(seed)
            if seed in SWITCHES:
                wrong = mismatches(r)
                assert bool(wrong)==(label=='WWW')
                print(seed,'target',SWITCHES[seed],wrong)
    assert len(seen)==12
    for _,label,r in select(root):
        seed = r[0][0]
        assert seed not in seen and score(r)==label
        seen.add(seed)
        wrong = mismatches(r)
        assert bool(wrong)==(label=='WWW')
        print(seed,'holdout',wrong)
    assert len(seen)==20


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('enable assertions')
    report(Path(sys.argv[1]))
